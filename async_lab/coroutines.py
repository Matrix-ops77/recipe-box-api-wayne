import asyncio


async def get_number():
    print("get_number: returning 7")
    return 7


async def compute_twice():
    print("compute_twice: waiting for get_number")
    number = await get_number()
    return number * 2


async def main():
    print("main: waiting for compute_twice")
    doubled = await compute_twice()
    return doubled


if __name__ == "__main__":
    result = asyncio.run(main())
    print("Final result from main:", result)
