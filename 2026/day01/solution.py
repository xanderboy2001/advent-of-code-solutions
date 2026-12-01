from pathlib import Path


def read_input_as_list() -> list[str]:
    return Path("./input.txt").read_text(encoding="utf8").splitlines()


def get_product(int_list: list[int]) -> int:
    product = 1
    for num in int_list:
        product: int = product * num
    return product


def main():
    count_dict: dict[int, int] = {}

    input_arr: list[int] = [int(item) for item in read_input_as_list()]

    for num in input_arr:
        if num not in count_dict:
            count_dict[num] = 1
        else:
            count_dict[num] += 1

    sorted_dict: dict[int, int] = dict(
        sorted(count_dict.items(), key=lambda item: item[1])
    )

    top_three: list[int] = [num for num in sorted_dict][-3:]
    top_three_product: int = get_product(int_list=top_three)

    bottom_three: list[int] = [num for num in sorted_dict][:3]
    bottom_three_product: int = get_product(int_list=bottom_three)

    print(f"Top three product: {top_three_product}")
    print(f"Bottom three product: {bottom_three_product}")


if __name__ == "__main__":
    main()
