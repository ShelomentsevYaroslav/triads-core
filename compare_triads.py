import pandas as pd

old = pd.read_csv("result_old.csv", sep=";")
new = pd.read_csv("result_new.csv", sep=";")

# создаём уникальный идентификатор триады
old["id"] = (
    old["center_pk"].astype(str) + "_" +
    old["left_pk"].astype(str) + "_" +
    old["right_pk"].astype(str)
)

new["id"] = (
    new["center_pk"].astype(str) + "_" +
    new["left_pk"].astype(str) + "_" +
    new["right_pk"].astype(str)
)

old_ids = set(old["id"])
new_ids = set(new["id"])

removed = old_ids - new_ids
added = new_ids - old_ids

print("Старых триад:", len(old))
print("Новых триад:", len(new))
print("Удалено триад:", len(removed))
print("Добавлено триад:", len(added))

# сохраняем отличия
old[old["id"].isin(removed)].to_csv("removed_triads.csv", sep=";", index=False)
new[new["id"].isin(added)].to_csv("added_triads.csv", sep=";", index=False)