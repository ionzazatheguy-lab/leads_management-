# ============================================
# CONFIG
# ============================================

# Lead filters
MIN_REVIEWS = None
MAX_REVIEWS = 5000
MIN_RATING  = 2.5
MAX_RATING  = 5.0

# Business types
BUSINESS_TYPES = [
    "hair salon",
    "beauty salon",
    "gym",
    "fitness center",
]

# Indian states & cities
STATE_CITIES = {
    "Maharashtra":      ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad"],
    "Delhi":            ["New Delhi", "Dwarka", "Rohini", "Lajpat Nagar", "Saket"],
    "Karnataka":        ["Bangalore", "Mysuru", "Hubli", "Mangalore"],
    "Tamil Nadu":       ["Chennai", "Coimbatore", "Madurai", "Salem", "Trichy"],
    "Telangana":        ["Hyderabad", "Warangal", "Nizamabad"],
    "Gujarat":          ["Ahmedabad", "Surat", "Vadodara", "Rajkot"],
    "Rajasthan":        ["Jaipur", "Jodhpur", "Udaipur", "Kota"],
    "West Bengal":      ["Kolkata", "Howrah", "Durgapur", "Asansol"],
    "Uttar Pradesh":    ["Lucknow", "Kanpur", "Agra", "Varanasi", "Noida"],
    "Punjab":           ["Chandigarh", "Ludhiana", "Amritsar", "Jalandhar"],
    "Haryana":          ["Gurugram", "Faridabad", "Ambala", "Panipat"],
    "Madhya Pradesh":   ["Bhopal", "Indore", "Jabalpur", "Gwalior"],
    "Kerala":           ["Kochi", "Thiruvananthapuram", "Kozhikode", "Thrissur"],
    "Andhra Pradesh":   ["Visakhapatnam", "Vijayawada", "Guntur", "Tirupati"],
    "Odisha":           ["Bhubaneswar", "Cuttack", "Rourkela"],
    "Bihar":            ["Patna", "Gaya", "Bhagalpur", "Muzaffarpur"],
    "Jharkhand":        ["Ranchi", "Jamshedpur", "Dhanbad"],
    "Assam":            ["Guwahati", "Silchar", "Dibrugarh"],
    "Himachal Pradesh": ["Shimla", "Manali", "Dharamsala"],
    "Uttarakhand":      ["Dehradun", "Haridwar", "Rishikesh"],
    "Goa":              ["Panaji", "Margao", "Vasco da Gama"],
    "Chhattisgarh":     ["Raipur", "Bhilai", "Bilaspur"],
}
