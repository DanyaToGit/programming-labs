"""Модуль учёта автоматизированного склада (AGV)."""
def search_component(inventory_dict, item_name):
    """Ищет компонент в словаре ячеек складирования.
    Возвращает кортеж (qty, zone) или None, если компонент не найден."""
    return inventory_dict.get(item_name)
def get_low_stock(inventory_dict, min_qty):
    """Возвращает список кортежей (item, qty) для компонентов с остатком < min_qty."""
    return [(item, qty) for item, (qty, zone) in inventory_dict.items() if qty < min_qty]
def get_storage_zones(inventory_dict):
    """Извлекает множество уникальных буквенных зон хранения."""
    return {zone for (qty, zone) in inventory_dict.values()}