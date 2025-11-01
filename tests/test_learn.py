# Then the order will (styp by stype )be coding from :
# # 1. `config/settings.py`
# # 2. `models/contact.py`
# # 3. `utils/logger.py`
# # 4. `database/db_manager.py`
# # 5. `services/contact_service.py`
# # 6. `ui/contact_ui.py`
# # 7. `main.py`

# ================================
# # 1 : coding config settings
# from config.settings import settings

# # Test code to verify settings import
# print("=== Testing Settings Import ===")
# print(f"DATABASE NAME: {settings.DATANAME}")
# print(f"PAGE_SIZE: {settings.PAGE_SIZE}")
# print(f"MAX_NAME_LENGTH: {settings.MAX_NAME_LENGTH}")
# print(f"MAX_PHONE_LENGTH: {settings.MAX_PHONE_LENGTH}")
# print(f"MAX_EMAIL_LENGTH: {settings.MAX_EMAIL_LENGTH}")
# print(f"LOG_LEVEL: {settings.LOG_LEVEL}")

# # Test fuzzy search weights
# print("\n=== Fuzzy Search Weights ===")
# for field, weight in settings.FUZZY_SEARCH_WEIGHTS.items():
#     print(f"{field}: {weight}")

# print("\n✅ Settings import successful!")
# ================================

# 2. coding  models contact
from config.settings import Settings
from models.contact import Contact

###21. creat logic the validates a name length against the max length from settings ###
