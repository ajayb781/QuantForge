from time import perf_counter

from src.tasks.backtest_tasks import test_task

start = perf_counter()

task1 = test_task.delay(10, 20)
task2 = test_task.delay(30, 40)

submitted = perf_counter()

print(f"Submission: {submitted - start:.3f}s")

print("Task 1:", task1.get(timeout=30))

first = perf_counter()

print(f"First result: {first - submitted:.3f}s")

print("Task 2:", task2.get(timeout=30))

end = perf_counter()

print(f"Second result: {end - first:.3f}s")
print(f"Total time: {end - start:.3f}s")