"""Cross-platform user data directory resolver for Live Studio (Linux, Windows, macOS)."""
import os


def get_gp200_root() -> str:
    """Resolve user GP200 data root cleanly across Spanish/English/Global Linux & Windows.
    - Preserves ~/Documentos/GP200 if it already exists or ~/Documentos exists.
    - Falls back to ~/Documents/GP200 on English/Global Windows/macOS/Linux when ~/Documents exists.
    """
    home = os.path.expanduser("~")
    es_root = os.path.join(home, "Documentos", "GP200")
    en_root = os.path.join(home, "Documents", "GP200")
    if os.path.isdir(es_root):
        return es_root
    if os.path.isdir(en_root):
        return en_root
    if os.path.isdir(os.path.join(home, "Documentos")):
        return es_root
    if os.path.isdir(os.path.join(home, "Documents")):
        return en_root
    return es_root


GP200_ROOT = get_gp200_root()
BACKUP_ROOT = os.path.join(GP200_ROOT, "backups")
OFFLINE_PRESETS_DIR = os.path.join(GP200_ROOT, "offline-presets")
CLOUD_PRESETS_DIR = os.path.join(GP200_ROOT, "cloud-presets")
SCENES_DIR = os.path.join(GP200_ROOT, "scenes")
FW_ROOT = os.path.join(GP200_ROOT, "firmware")
IR_LIB_DIR = os.path.join(GP200_ROOT, "ir-library")
NAM_LIB_DIR = os.path.join(GP200_ROOT, "nam-library")
SNAPTONE_LIB_DIR = os.path.join(GP200_ROOT, "snaptone-library")
VAULT_DIR = os.path.join(GP200_ROOT, "gp200-vault")
FLASH_LOGS_DIR = os.path.join(BACKUP_ROOT, "flash-logs")
