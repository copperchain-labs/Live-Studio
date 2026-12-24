"""Cross-platform user data directory resolver & safe atomic writes for Live Studio (Linux, Windows, macOS)."""
import os
import sys
import time


def _windows_documents_dir() -> str | None:
    """Resolve real Windows Documents folder (including OneDrive redirection) via SHGetKnownFolderPath."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class GUID(ctypes.Structure):
            _fields_ = [
                ("Data1", wintypes.DWORD),
                ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD),
                ("Data4", ctypes.c_ubyte * 8),
            ]

        # FOLDERID_Documents = {FDD39AD0-238F-46AF-ADB4-6C85480369C7}
        fid_docs = GUID(
            0xFDD39AD0, 0x238F, 0x46AF,
            (ctypes.c_ubyte * 8)(0xAD, 0xB4, 0x6C, 0x85, 0x48, 0x03, 0x69, 0xC7),
        )
        shell32 = ctypes.WinDLL("shell32")
        ole32 = ctypes.WinDLL("ole32")
        shell32.SHGetKnownFolderPath.argtypes = [
            ctypes.POINTER(GUID), wintypes.DWORD, wintypes.HANDLE, ctypes.POINTER(ctypes.c_wchar_p)
        ]
        shell32.SHGetKnownFolderPath.restype = ctypes.c_long
        ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]
        ole32.CoTaskMemFree.restype = None

        p_path = ctypes.c_wchar_p()
        hr = shell32.SHGetKnownFolderPath(ctypes.byref(fid_docs), 0, None, ctypes.byref(p_path))
        if hr == 0 and p_path.value:
            val = str(p_path.value)
            ole32.CoTaskMemFree(p_path)
            if os.path.isdir(val):
                return val
    except Exception:
        pass
    return None


def atomic_replace(src: str, dst: str, retries: int = 8) -> None:
    """Windows-safe os.replace() with brief retry on transient Defender/Indexer PermissionError locks."""
    if sys.platform != "win32":
        os.replace(src, dst)
        return
    last_err: Exception | None = None
    for attempt in range(max(1, retries)):
        try:
            os.replace(src, dst)
            return
        except PermissionError as e:
            last_err = e
            time.sleep(0.025 * (attempt + 1))
    if last_err is not None:
        raise last_err


def get_gp200_root() -> str:
    """Resolve user GP200 data root cleanly across Spanish/English/Global Linux, Windows & macOS.
    - Always preserves an already-existing GP200 folder first (Documentos, Documents, or Windows KnownFolder/OneDrive).
    - Uses Windows SHGetKnownFolderPath(FOLDERID_Documents) when creating on Windows so OneDrive-backed Documents work.
    """
    home = os.path.expanduser("~")
    es_root = os.path.join(home, "Documentos", "GP200")
    en_root = os.path.join(home, "Documents", "GP200")
    win_docs = _windows_documents_dir()
    win_root = os.path.join(win_docs, "GP200") if win_docs else None

    for existing in (es_root, en_root, win_root):
        if existing and os.path.isdir(existing):
            return existing
    if win_root:
        return win_root
    if os.path.isdir(os.path.join(home, "Documentos")):
        return es_root
    if os.path.isdir(os.path.join(home, "Documents")):
        return en_root
    return en_root if sys.platform == "win32" else es_root


GP200_ROOT = get_gp200_root()
BACKUP_ROOT = os.path.join(GP200_ROOT, "backups")
OFFLINE_PRESETS_DIR = os.path.join(GP200_ROOT, "offline-presets")
CLOUD_PRESETS_DIR = os.path.join(GP200_ROOT, "cloud-presets")
SAVED_PRESETS_DIR = os.path.join(GP200_ROOT, "saved-presets")
SCENES_DIR = os.path.join(GP200_ROOT, "scenes")
FW_ROOT = os.path.join(GP200_ROOT, "firmware")
IR_LIB_DIR = os.path.join(GP200_ROOT, "ir-library")
NAM_LIB_DIR = os.path.join(GP200_ROOT, "nam-library")
SNAPTONE_LIB_DIR = os.path.join(GP200_ROOT, "snaptone-library")
VAULT_DIR = os.path.join(GP200_ROOT, "gp200-vault")
FLASH_LOGS_DIR = os.path.join(BACKUP_ROOT, "flash-logs")
