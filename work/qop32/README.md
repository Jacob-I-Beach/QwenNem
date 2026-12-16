# Choose Qwen

A Windows picker for the existing local installation. The source in this repository documents the launcher. A public checkout by itself lacks the private profiles, launchers, weights and runtime. The picker never downloads or installs those components.

## Everyday use

Open **Choose Qwen** from the desktop or Start. The badge shows which session the chooser can detect. Finish the current turn and quit Desktop normally before switching. Leave the picker open. It checks again every two seconds and enables the selected launcher when Desktop has closed. Each launch is a single choice. The default shortcuts still open Daily.

| Choice | Behavior |
|---|---|
| Chat → Daily | Original local SC117 with the normal sampler and current tools. |
| Chat → Sampling | Same weights, workspace and chat history. A launch-specific runtime supplies the alternate sampler. Thinking effort stays a separate control. |
| Chat → Role Trial | Ordinary SC117 with a separate experimental profile, workspace and tool guidance. |
| Chat → Sampling + Web | A disabled preview of the proposed comparison. The new web reader has only been tested independently. |
| Lab → R1 | First weight experiment, using its own Desktop profile from a closed start. Keep its terminal open until Desktop is closed. |
| Lab → R2, R3 or R4 | Direct terminal experiments. Each prompt starts fresh. Exit with `/quit` before switching. |

The selector never closes a running session, changes the current model or rewrites settings. The existing launchers retain their normal behavior, including loading or releasing weights, updating their own session state and writing real files on request. Finish phone sessions before changing modes. Process detection cannot establish that no other GPU workload is running.

## Validation

[PowerShell controller](Choose-Qwen.ps1) · [Native WPF interface](Chooser.xaml)

On the original Windows installation, `-VerifyOnly` loads the interface off screen and checks the status, local paths and launch availability before any launch handler is registered. The optional `-RenderSamples` switch renders synthetic states in software. This validates picker behavior only. Actual model launch and conversation switching require a separate live check.

## Next comparison

Cross the ordinary and sampled settings with the old and candidate readers. Use the same weights and effort for all arms. Measure frozen reading and live discovery separately. Compare answer support by claim, appropriate uncertainty, recovery after a weak result, exact references, useful completion time and intervention rate. Keep private sessions outside the shareable materials.

Use a neutral paired case. A library page lists a replacement fee. A separate section in the same agreement permits suspension. One version has no data on how often either outcome occurs. A second version adds an audited outcomes table. Check that the assistant finds the wider clause, distinguishes possibility from frequency, and changes its answer only when new evidence warrants it.
