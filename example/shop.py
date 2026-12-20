def shipping(total):
    return total > 500

def coupon(code):
    return code.strip().upper()

def cartons(units):
    return units // 12

