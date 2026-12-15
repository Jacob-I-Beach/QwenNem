// Opt-in training readout from the same final hyper-connection buffers used by CUDA.
impl<'a> GpuModel<'a> {
    pub fn student_mix_features(&self, row: usize) -> anyhow::Result<Vec<f32>> {
        let t = self.tail();
        let c = &t.m.cfg;
        anyhow::ensure!(c.hc_n == 4 && c.n_embd == 2048 && c.hc_rank == 256, "unexpected readout dimensions");
        let mut result = Vec::with_capacity(18688);
        for (name, width) in [("xn", c.hc_n*c.n_embd), ("lo", c.hc_rank),
                              ("hg", c.hc_n*c.n_embd), ("h", c.n_embd)] {
            result.extend(t.gpu.get::<f32>(&t.bufs[name], row*width, width)?);
        }
        Ok(result)
    }

    pub fn student_output_row(&self, id: usize) -> anyhow::Result<Vec<f32>> {
        let t = self.tail();
        let matrix = t.m.w.get("output.weight")?;
        anyhow::ensure!(id < matrix.rows, "token outside the output vocabulary");
        let mut result=vec![0.0;matrix.cols];
        matrix.row(id,&mut result);
        Ok(result)
    }
}
