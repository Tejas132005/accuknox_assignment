from .rectangle import Rectangle


def main():
    rectangle = Rectangle(length=10, width=5)

    print(rectangle)
    for dimension in rectangle:
        print(dimension)

    # A second iteration works because __iter__ creates a fresh generator.
    print("Second pass:", list(rectangle))


if __name__ == "__main__":
    main()
