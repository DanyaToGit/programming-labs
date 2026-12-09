import sys
from variant_mod import search_component, get_low_stock, get_storage_zones
def main():
    min_qty = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    inventory = {
        'Resistor 10k': (120, 'Zone-A'),
        'Capacitor 100uF': (30, 'Zone-B'),
        'Microcontroller': (15, 'Zone-A'),
        'Relay 12V': (80, 'Zone-C'),
    }
    print("=== УЧЕТ АВТОМАТИЗИРОВАННОГО СКЛАДА ===")
    low_stock = get_low_stock(inventory, min_qty)
    print(f"Дефицитные детали (<{min_qty} шт): {low_stock}")
    zones = get_storage_zones(inventory)
    print(f"Буквенные зоны хранения (set): {zones}")
if __name__ == "__main__":
    main()