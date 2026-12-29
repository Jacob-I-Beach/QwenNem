//! Studio Runtime research prototype. Owned by one serialized inference lane.
//! The host supplies task identity. Tokens are the backend's final rendered IDs.
//! No filesystem, network, user actions or authorization data enter this module.

#[derive(Debug, Copy, Clone, Eq, PartialEq)]
pub struct Key {
    pub owner: u64,
    pub conversation: u64,
    pub revision: u64,
    pub generation: u64,
}

#[derive(Debug, Copy, Clone, Eq, PartialEq)]
pub enum Event {
    Arm(Key),
    Interrupt(Key),
    Return(Key),
    Clear,
}

impl Event {
    /// Trusted adapter only. Zero or malformed fields neither save nor restore.
    pub fn parse(raw: Option<[u64; 5]>) -> Self {
        match raw {
            Some([op, owner, conversation, revision, generation])
                if owner != 0 && conversation != 0 && revision != 0 && generation != 0 => {
                let k = Key { owner, conversation, revision, generation };
                match op {
                    1 => Self::Arm(k),
                    2 => Self::Interrupt(k),
                    3 => Self::Return(k),
                    _ => Self::Clear,
                }
            }
            _ => Self::Clear,
        }
    }
}

#[derive(Debug, Copy, Clone, Eq, PartialEq)]
pub enum Miss {
    Empty,
    Owner,
    Expired,
    Size,
    Changed,
    Copy,
    NotInterrupted,
}

struct Entry<T> {
    key: Key,
    tokens: Box<[u32]>,
    deadline_ms: u64,
    image: Option<T>,
}

/// One foreground entry per engine worker. A miss can only request recompute.
pub struct Slot<T> {
    entry: Option<Entry<T>>,
    max_tokens: usize,
    max_payload: usize,
    lifetime_ms: u64,
}

impl<T> Slot<T> {
    pub fn new(max_tokens: usize, max_payload: usize, lifetime_ms: u64) -> Self {
        Self { entry: None, max_tokens, max_payload, lifetime_ms }
    }

    pub fn clear(&mut self) { self.entry = None; }

    /// Remember identity now. Defer all expensive copies until an interruption.
    pub fn arm(&mut self, key: Key, tokens: &[u32], now: u64) -> Result<(), Miss> {
        self.clear();
        if tokens.is_empty() || tokens.len() > self.max_tokens || self.lifetime_ms == 0 {
            return Err(Miss::Size);
        }
        self.entry = Some(Entry {
            key, tokens: tokens.into(),
            deadline_ms: now.saturating_add(self.lifetime_ms), image: None,
        });
        Ok(())
    }

    fn check(&mut self, key: Key, now: u64) -> Result<(), Miss> {
        let entry = self.entry.as_ref().ok_or(Miss::Empty)?;
        let error = if entry.key != key {
            Miss::Owner
        } else if now >= entry.deadline_ms {
            Miss::Expired
        } else {
            return Ok(());
        };
        self.clear();
        Err(error)
    }

    /// The adapter must bound allocations before copying, and report actual
    /// payload bytes. Later helpers cannot overwrite the foreground image.
    pub fn interrupt<F>(&mut self, key: Key, current: &[u32], now: u64, capture: F)
        -> Result<usize, Miss>
    where F: FnOnce(usize) -> Option<(T, usize)> {
        self.check(key, now)?;
        let entry = self.entry.as_ref().unwrap();
        if entry.image.is_some() { return Ok(0); }
        if entry.tokens.as_ref() != current {
            self.clear();
            return Err(Miss::Changed);
        }
        let Some((image, cost)) = capture(self.max_payload) else {
            self.clear();
            return Err(Miss::Copy);
        };
        if cost == 0 || cost > self.max_payload {
            self.clear();
            return Err(Miss::Size);
        }
        self.entry.as_mut().unwrap().image = Some(image);
        Ok(cost)
    }

    /// Consume before restore. An identical request would require the final
    /// logits as well. This protocol only accepts strict extensions.
    pub fn resume(&mut self, key: Key, actual: &[u32], now: u64)
        -> Result<(usize, T), Miss> {
        self.check(key, now)?;
        let entry = self.entry.take().unwrap();
        if actual.len() <= entry.tokens.len() || !actual.starts_with(&entry.tokens) {
            return Err(Miss::Changed);
        }
        Ok((entry.tokens.len(), entry.image.ok_or(Miss::NotInterrupted)?))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const K: Key = Key {owner: 4, conversation: 3, revision: 2, generation: 1};
    fn full() -> Slot<u8> {
        let mut s = Slot::new(4, 12, 10);
        s.arm(K,&[10,11,12],1).unwrap();
        assert_eq!(s.interrupt(K,&[10,11,12],2,|limit| Some((7,limit))),Ok(12));
        s
    }
    #[test] fn studio_shared_return_is_single_use() {
        let mut s=full();
        assert_eq!(s.interrupt(K,&[90],4,|_| panic!()),Ok(0));
        assert_eq!(s.resume(K,&[10,11,12,13],7),Ok((3,7)));
        assert_eq!(s.resume(K,&[10,11,12,13],8),Err(Miss::Empty));
    }
    #[test] fn studio_no_foreign_state() {
        for k in [Key {owner:1,..K}, Key {conversation:9,..K}, Key {revision:5,..K}, Key {generation:2,..K}] {
            let mut s=full();
            assert_eq!(s.resume(k,&[10,11,12,13],7),Err(Miss::Owner));
            assert_eq!(s.resume(K,&[10,11,12,13],8),Err(Miss::Empty));
        }
    }
    #[test] fn studio_no_changed_prefix() {
        for input in [vec![10,11],vec![10,11,12],vec![10,11,7,13],vec![11,11,12,13]] {
            assert_eq!(full().resume(K,&input,6),Err(Miss::Changed));
        }
    }
    #[test] fn studio_budgets_and_copy_failure() {
        let mut s: Slot<u8>=Slot::new(3,5,9);
        assert_eq!(s.arm(K,&[9;4],1),Err(Miss::Size));
        s.arm(K,&[9;3],1).unwrap();
        assert_eq!(s.interrupt(K,&[9;3],2,|_|None),Err(Miss::Copy));
        assert_eq!(s.resume(K,&[9;4],3),Err(Miss::Empty));
        s.arm(K,&[9;3],3).unwrap();
        assert_eq!(s.interrupt(K,&[9;3],4,|_|Some((1,6))),Err(Miss::Size));
        s.arm(K,&[9;3],5).unwrap();
        assert_eq!(s.interrupt(K,&[9;2],6,|_|panic!()),Err(Miss::Changed));
    }
    #[test] fn studio_expiry_cancellation_and_replacement() {
        assert_eq!(full().resume(K,&[10,11,12,13],11),Err(Miss::Expired));
        let mut s=full();
        s.clear();
        assert_eq!(s.resume(K,&[10,11,12,13],7),Err(Miss::Empty));
        let mut s=full();
        s.arm(K,&[10,11,12],7).unwrap();
        assert_eq!(s.resume(K,&[10,11,12,13],8),Err(Miss::NotInterrupted));
    }
    #[test] fn studio_message_tags_are_typed() {
        assert_eq!(Event::parse(Some([1,4,3,2,1])),Event::Arm(K));
        assert_eq!(Event::parse(Some([2,4,3,2,1])),Event::Interrupt(K));
        assert_eq!(Event::parse(Some([3,4,3,2,1])),Event::Return(K));
        for r in [None,Some([0,4,3,2,1]),Some([2,4,0,2,1]),Some([9,4,3,2,1])] {
            assert_eq!(Event::parse(r),Event::Clear);
        }
    }
}
