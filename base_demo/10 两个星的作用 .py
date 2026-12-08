def test(a, b, c):
    print(f"a={a}, b={b}, c={c}")


# 准备字典
my_dict = {"a": 1, "b": 2, "c": 3}

# 不用 **
test(my_dict)          # 报错！

# 用 **
test(**my_dict)        # 输出：a=1, b=2, c=3
