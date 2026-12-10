import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGINAL = os.path.dirname(HERE)

FULL_ADV_DESCRIPTION = "Advanced Switch 10 GigE Copper/Fiber 44 port copper 4 port fiber"
SHORT_ADV_DESCRIPTION = "Advanced Switch 10GigE 44 port copper 4 port fiber"

# Same statement as the Framingham query in the parent queries.sql.
FRAMINGHAM_OLD = """
SELECT COUNT(*)
FROM Orders
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
WHERE Customers.City = 'Framingham'
  AND Customers.State = 'Massachusetts';
"""

# Same statement as the return-share query in the parent queries.sql.
RETURN_RATE_OLD = """
SELECT SKU,
       ReturnCount,
       (ReturnCount / TotalReturns.TotalReturnCount) * 100 AS ReturnPercentage
FROM (
    SELECT o.SKU,
           COUNT(r.OrderID) AS ReturnCount
    FROM Orders o
    JOIN RMA r ON o.OrderID = r.OrderID
    GROUP BY o.SKU
) AS ReturnCounts
JOIN (
    SELECT COUNT(*) AS TotalReturnCount FROM RMA
) AS TotalReturns
ORDER BY ReturnPercentage DESC;
"""

# Same statement as enhanced/queries.sql. StateCode MA includes the rows stored as MA.
FRAMINGHAM_NEW = """
SELECT COUNT(*)
FROM Orders
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
WHERE Customers.City = 'Framingham'
  AND Customers.StateCode = 'MA';
"""

RETURN_RATE_NEW = """
SELECT SKU, ReturnCount, ReturnPercentage
FROM ProductReturnRate
ORDER BY ReturnPercentage DESC;
"""

NORTHWEST_NEW = """
SELECT COUNT(*) AS ReturnCount, Orders.SKU
FROM Orders
INNER JOIN RMA ON Orders.OrderID = RMA.OrderID
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
INNER JOIN States ON Customers.StateCode = States.StateCode
WHERE States.Region = 'Northwest'
GROUP BY Orders.SKU
ORDER BY ReturnCount DESC
LIMIT 3;
"""

RMA_5175 = """
SELECT Status, Step
FROM RMA
WHERE OrderID = 5175;
"""


def read(path):
    handle = open(path, encoding="utf-8")
    text = handle.read()
    handle.close()
    return text


def new_db():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    return db


def main():
    old = new_db()
    create_sql = read(os.path.join(ORIGINAL, "Original", "create.sql"))
    # create.sql starts with CREATE DATABASE. SQLite runs the three CREATE TABLE statements only.
    table_start = create_sql.index("CREATE TABLE Customers")
    table_end = create_sql.index("INSERT INTO Customers")
    old.executescript(create_sql[table_start:table_end])
    old.execute("PRAGMA foreign_keys = ON")
    old.executescript(read(os.path.join(HERE, "seed_old.sql")))

    new = new_db()
    new.executescript(read(os.path.join(HERE, "create.sql")))
    new.execute("PRAGMA foreign_keys = ON")
    new.executescript(read(os.path.join(HERE, "states.sql")))
    new.executescript(read(os.path.join(HERE, "seed_new.sql")))

    old_framingham = old.execute(FRAMINGHAM_OLD).fetchone()[0]
    new_framingham = new.execute(FRAMINGHAM_NEW).fetchone()[0]
    assert old_framingham == 1
    assert new_framingham == 2

    # Old scan walks every customer. The index path reads the Framingham MA rows, then their orders.
    examined_old = 0
    for customer in old.execute("SELECT CustomerID FROM Customers"):
        examined_old = examined_old + 1
    examined_new = 0
    match_ids = []
    for customer in new.execute("SELECT CustomerID, City, StateCode FROM Customers"):
        if customer[1] == "Framingham" and customer[2] == "MA":
            examined_new = examined_new + 1
            match_ids.append(customer[0])
    for order in new.execute("SELECT CustomerID FROM Orders"):
        if order[0] in match_ids:
            examined_new = examined_new + 1
    assert examined_old == 8
    assert examined_new == 4

    old_rates = {}
    for row in old.execute(RETURN_RATE_OLD):
        old_rates[row[0]] = row[1]
    assert old_rates["BAS-48-1C"] == 1
    assert old_rates["BAS-48-1 C"] == 1

    new_rates = {}
    for row in new.execute(RETURN_RATE_NEW):
        new_rates[row[0]] = row
    assert "BAS-48-1 C" not in new_rates
    assert new_rates["BAS-48-1C"][1] == 2
    # 2 returns out of 7, times 100.
    expected_percent = 2 * 100 / 7
    assert abs(new_rates["BAS-48-1C"][2] - expected_percent) < 0.001

    for row in new.execute("SELECT SKU FROM Products"):
        assert " " not in row[0]

    # SQLite needs the word AS. queries.sql has the MySQL statement, which has no AS.
    # The state list still says Oredong, so Oregon is left out.
    old.executescript("""
        CREATE TABLE NWORDERS AS
        SELECT
            Orders.OrderID AS OrderID,
            Orders.CustomerID AS CustomerID,
            Orders.SKU AS SKU,
            Orders.Description AS Description
        FROM Orders
        INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
        WHERE Customers.State IN ('Washington', 'Oredong', 'Idaho', 'Montana');
    """)
    old_skus = []
    for row in old.execute("""
        SELECT COUNT(*), SKU
        FROM NWORDERS
        INNER JOIN RMA ON NWORDERS.OrderID = RMA.OrderID
        GROUP BY SKU
        ORDER BY COUNT(*) DESC
        LIMIT 3;
    """):
        old_skus.append(row[1])
    assert "ADV-24-10C" not in old_skus
    assert "ADV-48-10F" in old_skus
    assert "ENT-24-10F" in old_skus

    new_skus = []
    for row in new.execute(NORTHWEST_NEW):
        new_skus.append(row[1])
    assert "ADV-24-10C" in new_skus
    assert "ADV-48-10F" in new_skus
    assert "ENT-24-10F" in new_skus

    short = old.execute("SELECT Description FROM Orders WHERE SKU = 'ADV-48-10F'").fetchone()[0]
    stored = new.execute("SELECT Description FROM Products WHERE SKU = 'ADV-48-10F'").fetchone()[0]
    assert short == SHORT_ADV_DESCRIPTION
    assert len(short) <= 50
    assert stored == FULL_ADV_DESCRIPTION
    assert len(stored) > 50

    pending = ("Pending", "Awaiting customer Documentation")
    assert old.execute(RMA_5175).fetchone() == pending
    assert new.execute(RMA_5175).fetchone() == pending

    rejected = "SELECT COUNT(*) FROM RMA WHERE Reason = 'Rejected'"
    assert old.execute(rejected).fetchone()[0] == 1
    assert new.execute(rejected).fetchone()[0] == 1

    before = old.execute("SELECT COUNT(*) FROM RMA").fetchone()[0]
    old.execute(
        "INSERT INTO RMA (RMAID, OrderID, Step, Status, Reason) "
        "VALUES (9000, NULL, 'None', 'Pending', 'Other')"
    )
    after = old.execute("SELECT COUNT(*) FROM RMA").fetchone()[0]
    joined = old.execute(
        "SELECT COUNT(RMA.OrderID) FROM Orders "
        "JOIN RMA ON Orders.OrderID = RMA.OrderID "
        "WHERE Orders.SKU = 'BAS-48-1C'"
    ).fetchone()[0]
    assert after == before + 1
    assert joined == 1
    try:
        new.execute(
            "INSERT INTO RMA (RMAID, OrderID, Step, Status, Reason) "
            "VALUES (9000, NULL, 'None', 'Pending', 'Other')"
        )
        raise AssertionError("null order was accepted")
    except sqlite3.IntegrityError:
        new.rollback()

    old.execute(
        "INSERT INTO Orders (OrderID, CustomerID, SKU, Description) "
        "VALUES (9001, NULL, 'FREE-SKU', 'none')"
    )
    assert old.execute("SELECT CustomerID FROM Orders WHERE OrderID = 9001").fetchone()[0] is None
    try:
        new.execute(
            "INSERT INTO Orders (OrderID, CustomerID, SKU) "
            "VALUES (9001, NULL, 'ADV-24-10C')"
        )
        raise AssertionError("null customer was accepted")
    except sqlite3.IntegrityError:
        new.rollback()
    try:
        new.execute(
            "INSERT INTO Orders (OrderID, CustomerID, SKU) "
            "VALUES (9002, 1, 'NO-SUCH')"
        )
        raise AssertionError("unknown sku was accepted")
    except sqlite3.IntegrityError:
        new.rollback()

    print("framingham orders old", old_framingham, "new", new_framingham)
    print("rows examined old", examined_old, "new", examined_new)
    print("ok")


if __name__ == "__main__":
    main()
