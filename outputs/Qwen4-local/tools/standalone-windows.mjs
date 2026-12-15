// The native operation rechecks both the directory identity and conversation root on each call.
export function windowsFolderInUse(error) {
  return process.platform === "win32" && error?.syscall === "rename" &&
    ["EBUSY", "EPERM", "EACCES"].includes(error.code);
}

export async function stageWhenReleased(stage) {
  for (const delay of [0, 60, 180, 350, 600]) {
    if (delay) await new Promise(resolve => setTimeout(resolve, delay));
    try {
      return await stage();
    } catch (error) {
      if (!windowsFolderInUse(error) || delay === 600) throw error;
    }
  }
}
