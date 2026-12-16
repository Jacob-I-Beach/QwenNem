# Independent public web reader

[Report](../../outputs/Qwen4-web-research/report.md) · [Design](../../outputs/Qwen4-web-research/methods.md) · [Offline audit](../../outputs/Qwen4-web-research/README.md)

The Python service is an uninstalled research candidate. It has no language-model dependency. The online study and local adapter expect the earlier lab files. The synthetic suite also needs lxml. PDF extraction uses pypdf in a bounded child process. Use the offline audit to review the stored results without these dependencies or external requests. No source pages or personal chat records are included in the public bundle.
