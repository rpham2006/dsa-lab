"""Sorting algorithms. Each takes a list of numbers and a Recorder."""

from .trace import Recorder


def bubble_sort(values: list[int], rec: Recorder) -> None:
    a, n = list(values), len(values)
    rec.add(a, "Start. Bubble sort compares neighbours and swaps them when they are out of order.")
    for end in range(n - 1, 0, -1):
        swapped = False
        for j in range(end):
            rec.add(a, f"Compare {a[j]} and {a[j + 1]}.", focus=[j, j + 1],
                    compare=[j, j + 1], sorted=range(end + 1, n))
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                rec.add(a, f"{a[j + 1]} is bigger, so they swap places.", focus=[j, j + 1],
                        swap=[j, j + 1], sorted=range(end + 1, n))
        if not swapped:
            break
    rec.add(a, "Sorted!", sorted=range(n))


def insertion_sort(values: list[int], rec: Recorder) -> None:
    a, n = list(values), len(values)
    rec.add(a, "Start. Insertion sort grows a sorted part on the left, one item at a time.", sorted=[0])
    for i in range(1, n):
        j = i
        while j > 0:
            rec.add(a, f"Compare {a[j - 1]} and {a[j]}.", focus=[j - 1, j],
                    compare=[j - 1, j], sorted=range(i))
            if a[j - 1] <= a[j]:
                break
            a[j - 1], a[j] = a[j], a[j - 1]
            rec.add(a, f"{a[j]} is bigger, so it moves right.", focus=[j - 1, j],
                    swap=[j - 1, j], sorted=range(i))
            j -= 1
    rec.add(a, "Sorted!", sorted=range(n))


def selection_sort(values: list[int], rec: Recorder) -> None:
    a, n = list(values), len(values)
    rec.add(a, "Start. Selection sort finds the smallest item and moves it to the front.")
    for i in range(n - 1):
        low = i
        rec.add(a, f"Look for the smallest item from position {i} onwards.", focus=[i],
                min=[low], sorted=range(i))
        for j in range(i + 1, n):
            rec.add(a, f"Compare {a[j]} with the smallest so far, {a[low]}.", focus=[low, j],
                    compare=[j], min=[low], sorted=range(i))
            if a[j] < a[low]:
                low = j
                rec.add(a, f"{a[low]} is the new smallest.", focus=[low], min=[low], sorted=range(i))
        if low != i:
            a[i], a[low] = a[low], a[i]
            rec.add(a, f"Swap {a[i]} into position {i}.", focus=[i, low], swap=[i, low], sorted=range(i + 1))
    rec.add(a, "Sorted!", sorted=range(n))


def merge_sort(values: list[int], rec: Recorder) -> None:
    a, n = list(values), len(values)
    rec.add(a, "Start. Merge sort splits the list in half, sorts each half, then merges them.")

    def sort(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        rec.add(a, f"Split positions {lo} to {hi} into {lo} to {mid} and {mid + 1} to {hi}.",
                focus=range(lo, hi + 1), range=range(lo, hi + 1))
        sort(lo, mid)
        sort(mid + 1, hi)
        left, right = a[lo:mid + 1], a[mid + 1:hi + 1]
        i = j = 0
        for k in range(lo, hi + 1):
            if j == len(right) or (i < len(left) and left[i] <= right[j]):
                a[k] = left[i]
                note = f"Take {left[i]} from the left half."
                i += 1
            else:
                a[k] = right[j]
                note = f"Take {right[j]} from the right half."
                j += 1
            rec.add(a, f"{note} Write it to position {k}.", focus=[k], write=[k], range=range(lo, hi + 1))

    sort(0, n - 1)
    rec.add(a, "Sorted!", sorted=range(n))


def quick_sort(values: list[int], rec: Recorder) -> None:
    a, n = list(values), len(values)
    done: list[int] = []
    rec.add(a, "Start. Quick sort picks a pivot and puts smaller items before it, bigger after it.")

    def sort(lo: int, hi: int) -> None:
        if lo > hi:
            return
        if lo == hi:
            done.append(lo)
            rec.add(a, f"{a[lo]} is alone, so it is already in place.", focus=[lo], sorted=done)
            return
        pivot = a[hi]
        rec.add(a, f"The pivot is {pivot}, the last item of positions {lo} to {hi}.", focus=[hi],
                pivot=[hi], sorted=done)
        store = lo
        for j in range(lo, hi):
            rec.add(a, f"Compare {a[j]} with the pivot {pivot}.", focus=[j, hi], compare=[j],
                    pivot=[hi], sorted=done)
            if a[j] < pivot:
                if store != j:
                    a[store], a[j] = a[j], a[store]
                    rec.add(a, f"{a[store]} is smaller, so move it to the front part.",
                            focus=[store, j], swap=[store, j], pivot=[hi], sorted=done)
                store += 1
        a[store], a[hi] = a[hi], a[store]
        done.append(store)
        rec.add(a, f"Put the pivot {pivot} in its final place, position {store}.", focus=[store],
                swap=[store, hi], sorted=done)
        sort(lo, store - 1)
        sort(store + 1, hi)

    sort(0, n - 1)
    rec.add(a, "Sorted!", sorted=range(n))
