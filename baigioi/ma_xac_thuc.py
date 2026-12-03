def otp_value_v1(seed, counter, mod):
    if mod == 1:
        return 0
    if counter == 0:
        return 1
    return (otp_value_v1(seed, counter - 1, mod) * (seed % mod)) % mod


def otp_value_v2(seed, counter, mod):
    if mod == 1:
        return 0
    if counter == 0:
        return 1
    base = seed % mod
    half = otp_value_v2(base, counter // 2, mod)
    result = (half * half) % mod
    if counter % 2 == 1:
        result = (result * base) % mod
    return result


def otp_message(seed, counter, mod):
    if mod < 1 or mod > 1000000:
        return "Cấu hình thiết bị không hợp lệ."
    if counter < 0:
        return "Bộ đếm không hợp lệ."
    code = otp_value_v2(seed, counter, mod)
    return f"Mã xác thực lần {counter}: {code:06d}"


if __name__ == "__main__":
    print(otp_message(7, 3, 1000000))
    print(otp_message(123457, 10, 999983))
    print(otp_message(123457, 0, 999983))
    print(otp_message(5, 4, 1))
    print(otp_message(123457, -1, 999983))
    print(otp_message(123457, 5000, 999983))
    print(otp_message(123457, 1000000000, 999983))
