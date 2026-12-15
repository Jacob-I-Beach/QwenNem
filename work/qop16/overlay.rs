    /// Optional read-only backing for same-type, same-shape tensors in matched model experiments.
    fn apply_tensor_overlay(&mut self, manifest: &Path) -> anyhow::Result<()> {
        #[derive(serde::Deserialize)]
        #[serde(deny_unknown_fields)]
        struct Binding { offset: u64, span: u64, dims: Vec<u64>, ty: u32 }
        #[derive(serde::Deserialize)]
        #[serde(deny_unknown_fields)]
        struct Overlay { format: String, source: PathBuf, tensors: BTreeMap<String, Binding> }

        let overlay: Overlay = serde_json::from_reader(std::fs::File::open(manifest)?)
            .with_context(|| format!("invalid tensor overlay {}", manifest.display()))?;
        anyhow::ensure!(overlay.format == "same-layout-gguf-v1" && !overlay.tensors.is_empty(), "invalid overlay format or empty tensor set");
        let source = manifest.parent().unwrap_or_else(|| Path::new(".")).join(overlay.source).canonicalize()?;
        let file = std::fs::File::open(&source)?;
        let metadata = file.metadata()?;
        anyhow::ensure!(metadata.is_file(), "overlay source must be a regular file");
        let existing = self.files.iter().position(|(m,_)| m.1.canonicalize().ok().as_ref() == Some(&source));
        let index = existing.unwrap_or(self.files.len());
        let base = existing.map(|i| self.files[i].1 as u64).unwrap_or(0);
        let mut updates = Vec::with_capacity(overlay.tensors.len());
        for (name, binding) in overlay.tensors {
            let tensor = self.tensors.get(&name).with_context(|| format!("unknown overlay tensor {name}"))?;
            anyhow::ensure!(tensor.dims == binding.dims && tensor.ty == binding.ty, "overlay shape or type differs for {name}");
            let ty = GgmlType::from_u32(tensor.ty)?;
            let row_bytes = ty.row_bytes(*tensor.dims.first().context("overlay tensor has no dimensions")?) as u64;
            let size = tensor.dims.iter().skip(1).try_fold(row_bytes, |n, &dim| n.checked_mul(dim))
                .context("overlay tensor size exceeds address space")?;
            anyhow::ensure!(binding.span >= size && binding.span - size < 32, "overlay span differs for {name}");
            anyhow::ensure!(binding.offset % 32 == 0 && binding.offset.checked_add(binding.span).is_some_and(|e| e <= metadata.len()), "overlay range outside source for {name}");
            let offset = binding.offset.checked_sub(base).context("overlay offset before shard data")?;
            updates.push((name, offset));
        }
        if existing.is_none() {
            // The original backing is already counted for fits_ram. Only the binding changes.
            let mmap = unsafe { Mmap::map(&file)? };
            self.files.push((Map(Bytes::File(mmap), source.clone(), false), 0));
        }
        let count = updates.len();
        for (name, offset) in updates {
            let t = self.tensors.get_mut(&name).expect("validated overlay tensor");
            t.file = index;
            t.offset = offset;
        }
        crate::say!("research tensor overlay: {count} validated bindings from {}", source.display());
        Ok(())
    }

