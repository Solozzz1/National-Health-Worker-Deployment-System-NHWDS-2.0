# Core constants for NHWDS
# Provinces standardized to Zimbabwe's 10 provinces
PROVINCES = [
    "Bulawayo",
    "Harare",
    "Manicaland",
    "Mashonaland Central",
    "Mashonaland East",
    "Mashonaland West",
    "Masvingo",
    "Matabeleland North",
    "Matabeleland South",
    "Midlands",
]

# Convenience for Django form ChoiceField usage
PROVINCE_CHOICES = [(p, p) for p in PROVINCES]
