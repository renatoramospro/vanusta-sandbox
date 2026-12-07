def roman_to_int(s):
    roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    result = 0
    i = 0
    while i < len(s):
        current_value = roman_map[s[i]]
        if i + 1 < len(s):
            next_value = roman_map[s[i+1]]
            if current_value < next_value:
                result += next_value - current_value
                i += 2
                continue
        result += current_value
        i += 1
    return result

# --- testes do benchmark (não fazem parte da resposta) ---
assert roman_to_int('III') == 3
assert roman_to_int('IV') == 4
assert roman_to_int('IX') == 9
assert roman_to_int('LVIII') == 58
assert roman_to_int('MCMXCIV') == 1994
assert roman_to_int('MMMCMXCIX') == 3999
print("BENCHMARK_OK")