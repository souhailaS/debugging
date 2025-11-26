import time
from pyinstrument import Profiler


def calculate_fibonacci(n):
    if n <= 1:
        return n
    return calculate_fibonacci(n - 1) + calculate_fibonacci(n - 2)


def process_large_list():
    data = list(range(100000))
    result = []
    for item in data:
        if item % 2 == 0:
            result.append(item * 2)
    return result


def simulate_database_queries():
    results = []
    for i in range(10):
        time.sleep(0.1)
        results.append({"id": i, "data": f"record_{i}"})
    return results


def nested_loops():
    total = 0
    for i in range(100):
        for j in range(100):
            total += i * j
    return total


def main():
    calculate_fibonacci(20)
    process_large_list()
    simulate_database_queries()
    nested_loops()


if __name__ == '__main__':
    profiler = Profiler()
    profiler.start()

    main()

    profiler.stop()

    profiler.print()

    with open('pyinstrument_report.html', 'w') as f:
        f.write(profiler.output_html())
