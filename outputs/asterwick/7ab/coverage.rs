//! Admission rule for an optional *extra* history snapshot.
//! The caller still checks model, version, text-only layout, lease and available memory.
//! Nothing here authorizes reusing the state for an incoming request.

pub fn covered(
    history: &[u32],
    saved_owner: u64,
    prefix: &[u32],
    prefix_owner: u64,
    retained_if_resumed: bool,
    shape_fits: bool,
    chunk: usize,
) -> bool {
    if !(256..=8192).contains(&chunk) || !retained_if_resumed || !shape_fits {
        return false;
    }
    if prefix_owner != saved_owner || prefix.len() < 32768 || history.len() <= prefix.len() {
        return false;
    }
    let suffix = history.len() - prefix.len();
    suffix <= chunk + 1024 && suffix <= history.len() / 10 && history.starts_with(prefix)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn studio_coverage() {
        let mut source: Vec<u32> = (0..131192).collect();
        let fork = source[..127008].to_vec();
        assert!(covered(&source, 1, &fork, 1, true, true, 4096));
        assert!(!covered(&source, 1, &fork, 2, true, true, 4096));
        assert!(!covered(&source, 1, &fork, 1, false, true, 4096));
        assert!(!covered(&source, 1, &fork, 1, true, false, 4096));
        assert!(!covered(&source, 1, &fork, 1, true, true, 2048));
        assert!(!covered(&source, 1, &fork, 1, true, true, 0));
        assert!(!covered(&source, 1, &fork, 1, true, true, 9000));
        assert!(!covered(&source, 1, &source, 1, true, true, 4096));
        assert!(!covered(&fork, 1, &source, 1, true, true, 4096));
        assert!(!covered(&source[..30010], 1, &fork[..30009], 1, true, true, 4096));
        assert!(!covered(&source[..38000], 1, &fork[..34000], 1, true, true, 4096));
        assert!(covered(&source[..40000], 1, &fork[..36000], 1, true, true, 4096));
        source[0] ^= 1;
        assert!(!covered(&source, 1, &fork, 1, true, true, 4096));
        source[0] ^= 1;
        source[127007] ^= 1;
        assert!(!covered(&source, 1, &fork, 1, true, true, 4096));
        source[127007] ^= 1;
        source[127008] ^= 1;
        assert!(covered(&source, 1, &fork, 1, true, true, 4096));
    }
}
