# # config package initializer for contact_management_system

# __all__ = ["Config", "load_config", "get_config", "DEFAULT_CONFIG"]

# PACKAGE_DIR = Path(__file__).parent

# DEFAULT_CONFIG: Dict[str, Any] = {
#     "data_dir": str(PACKAGE_DIR.parent / "data"),
#     "contacts_file": "contacts.json",
#     "db_path": str(PACKAGE_DIR.parent / "data" / "contacts.db"),
#     "log_level": "INFO",
#     "max_contacts": 10000,
# }


# @dataclass(frozen=True)
# class Config:
#     data_dir: Path
#     contacts_file: Path
#     db_path: Path
#     log_level: str
#     max_contacts: int

#     @property
#     def contacts_path(self) -> Path:
#         return self.data_dir / self.contacts_file


# _config_instance: Optional[Config] = None


# def _merge(source: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
#     result = source.copy()
#     for k, v in override.items():
#         if v is not None:
#             result[k] = v
#     return result


# def load_config(path: Optional[Path | str] = None) -> Config:
#     """
#     Load configuration. Order of precedence:
#     1. Explicit path (JSON)
#     2. CONTACT_CMS_CONFIG environment variable (JSON file path)
#     3. config.json next to this __init__.py
#     4. DEFAULT_CONFIG
#     Environment variables can override individual values (DATA_DIR, CONTACTS_FILE, DB_PATH, LOG_LEVEL, MAX_CONTACTS).
#     """
#     cfg = DEFAULT_CONFIG.copy()

#     # file-based config
#     candidate = None
#     if path:
#         candidate = Path(path)
#     else:
#         env_path = os.getenv("CONTACT_CMS_CONFIG")
#         candidate = Path(env_path) if env_path else (PACKAGE_DIR / "config.json")
#     if candidate and candidate.exists():
#         try:
#             with candidate.open("r", encoding="utf-8") as f:
#                 file_cfg = json.load(f)
#             if isinstance(file_cfg, dict):
#                 cfg = _merge(cfg, file_cfg)
#         except Exception:
#             pass

#     # environment overrides
#     env_overrides = {}
#     if os.getenv("DATA_DIR"):
#         env_overrides["data_dir"] = os.getenv("DATA_DIR")
#     if os.getenv("CONTACTS_FILE"):
#         env_overrides["contacts_file"] = os.getenv("CONTACTS_FILE")
#     if os.getenv("DB_PATH"):
#         env_overrides["db_path"] = os.getenv("DB_PATH")
#     if os.getenv("LOG_LEVEL"):
#         env_overrides["log_level"] = os.getenv("LOG_LEVEL")
#     if os.getenv("MAX_CONTACTS"):
#         try:
#             env_overrides["max_contacts"] = int(os.getenv("MAX_CONTACTS"))
#         except Exception:
#             pass

#     cfg = _merge(cfg, env_overrides)

#     data_dir = Path(cfg["data_dir"])
#     contacts_file = Path(cfg["contacts_file"])
#     db_path = Path(cfg["db_path"])

#     # ensure data directory exists
#     try:
#         data_dir.mkdir(parents=True, exist_ok=True)
#     except Exception:
#         pass

#     return Config(
#         data_dir=data_dir,
#         contacts_file=contacts_file,
#         db_path=db_path,
#         log_level=str(cfg.get("log_level", "INFO")),
#         max_contacts=int(cfg.get("max_contacts", 10000)),
#     )


# def get_config() -> Config:
#     global _config_instance
#     if _config_instance is None:
#         _config_instance = load_config()
#     return _config_instance