# Quantigration updates

The original tables are `create.sql`, `load.sql`, and `queries.sql` in the original folder. They match the Codio work: Customers, Orders, and RMA.

The enhanced folder is the revised schema. Product text is on `Products`. State names are on `States`. `ProductReturnRate` is the return report.

The Codio CSV files are not here. `seed_old.sql` fills the original tables. `seed_new.sql` fills the revised tables. `states.sql` is the state list.

Run the check from the enhanced folder:

```
py -3 check.py
```

The check compares the original queries with the revised ones on that sample. `ProductReturnRate` counts `BAS-48-1 C` and `BAS-48-1C` as one SKU.
