// Only the post-reasoning substring may contain an executable tool declaration.
impl Hold {
    fn action_offset28(&self) -> usize {
        if self.protect28 && (self.open28 || self.text.trim_start().starts_with("<think>")) {
            self.text.find("</think>").map_or(self.text.len(), |k| k + "</think>".len())
        } else {0}
    }
    pub fn region28(&mut self, open:bool, protect:bool) {self.open28=open; self.protect28=protect;}
    pub fn action_text28(&self) -> &str { &self.text[self.action_offset28()..] }
    pub fn before_actions28(&self) -> &str { &self.text[..self.action_offset28()] }
}
