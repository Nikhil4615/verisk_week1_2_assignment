students = [
    ("Alice",[85,78,92]),
    ("Bob",[60,65,58]),
    ("Charlie",[95,90,93])
]

# part 1
dict1 = {name: tuple(marks) for name, marks in students}
print(dict1)

# part2
dict2 = {name: float(sum(marks)/len(marks)) for name, marks in students}
print(dict2)

# part3
for name, marks in dict2.items():
    if marks >= 75.0:
        print(name)

# part4
lst = [name for name, marks in dict2.items() if marks >= 75.0]
print(lst)

# part5
print(len(lst))