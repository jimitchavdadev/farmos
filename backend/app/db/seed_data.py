from datetime import date

SEED_POLYGONS = [
    (
        "North Terrace Block A",
        "Clay Loam",
        {
            "type": "Polygon",
            "coordinates": [
                [
                    [-121.745, 38.545],
                    [-121.740, 38.545],
                    [-121.740, 38.549],
                    [-121.745, 38.549],
                    [-121.745, 38.545],
                ]
            ],
        },
    ),
    (
        "Riverbend Block B",
        "Silty Loam",
        {
            "type": "Polygon",
            "coordinates": [
                [
                    [-121.739, 38.544],
                    [-121.733, 38.544],
                    [-121.733, 38.548],
                    [-121.739, 38.548],
                    [-121.739, 38.544],
                ]
            ],
        },
    ),
    (
        "South Ridge Block C",
        "Sandy Loam",
        {
            "type": "Polygon",
            "coordinates": [
                [
                    [-121.744, 38.540],
                    [-121.737, 38.540],
                    [-121.737, 38.5435],
                    [-121.744, 38.5435],
                    [-121.744, 38.540],
                ]
            ],
        },
    ),
]

SEED_CYCLES = [
    {
        "field_idx": 0,
        "crop_name": "Hard Red Wheat",
        "variety": "Patwin 515",
        "season": "2026-Spring",
        "planting_date": date(2026, 2, 10),
        "expected_harvest_date": date(2026, 6, 28),
        "stage": "flowering",
        "target_yield_kg": 95000,
        "status": "active",
    },
    {
        "field_idx": 1,
        "crop_name": "Sweet Maize",
        "variety": "Golden Bantam",
        "season": "2026-Summer",
        "planting_date": date(2026, 4, 2),
        "expected_harvest_date": date(2026, 8, 18),
        "stage": "vegetative",
        "target_yield_kg": 140000,
        "status": "active",
    },
    {
        "field_idx": 2,
        "crop_name": "Soybean",
        "variety": "Asgrow AG24",
        "season": "2026-Spring",
        "planting_date": date(2026, 1, 15),
        "expected_harvest_date": date(2026, 5, 25),
        "actual_harvest_date": date(2026, 5, 27),
        "stage": "harvested",
        "target_yield_kg": 62000,
        "status": "completed",
    },
]

SEED_INPUTS = [
    ("Urea 46-0-0", "fertilizer", "kg", 1200.0, 300.0, 0.68),
    ("Patwin Wheat Seed", "seed", "kg", 85.0, 150.0, 1.45),
    ("Neem Bio-Fungicide", "pesticide", "L", 64.0, 20.0, 18.5),
    ("Off-Road Diesel", "fuel", "L", 940.0, 250.0, 1.18),
]
