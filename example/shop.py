def shipping(total):
    return total > 500

def coupon(code):
    return code.upper()

def cartons(units):
    return (units + 11) // 12

