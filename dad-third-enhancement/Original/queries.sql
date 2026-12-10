SELECT COUNT(*)
FROM Orders
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
WHERE Customers.City = 'Framingham'
  AND Customers.State = 'Massachusetts';

SELECT COUNT(*)
FROM Customers
WHERE State = 'Massachusetts';

SELECT COUNT(*)
FROM Customers
WHERE City = 'Woonsocket'
  AND State = 'Rhode Island';

SELECT Status, Step
FROM RMA
WHERE OrderID = 5175;

SELECT COUNT(*), State
FROM Customers
GROUP BY State
ORDER BY COUNT(*) DESC;

SELECT COUNT(*), SKU
FROM Orders
GROUP BY SKU
LIMIT 3;

SELECT COUNT(*), SKU
FROM Orders
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
WHERE Customers.State IN ('Virgina', 'North Carolina', 'South Carolina', 'Georgia')
GROUP BY SKU
LIMIT 3;

CREATE TABLE NWORDERS
SELECT
    Orders.OrderID AS 'OrderID',
    Orders.CustomerID AS 'CustomerID',
    Orders.SKU AS 'SKU',
    Orders.Description AS 'Description'
FROM Orders
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
WHERE Customers.State IN ('Washington', 'Oredong', 'Idaho', 'Montana');

SELECT COUNT(*), SKU
FROM NWORDERS
INNER JOIN RMA ON NWORDERS.OrderID = RMA.OrderID
GROUP BY SKU
ORDER BY COUNT(*) DESC
LIMIT 3;

SELECT COUNT(*), SKU
FROM Orders
INNER JOIN RMA ON Orders.OrderID = RMA.OrderID
GROUP BY SKU
ORDER BY COUNT(*) DESC
LIMIT 3;

SELECT Collaborators.State, COUNT(*) AS NoReturns
FROM RMA
INNER JOIN Orders ON RMA.OrderID = Orders.OrderID
INNER JOIN Collaborators ON Orders.CustomerID = Collaborators.CustomerID
GROUP BY Collaborators.State
ORDER BY NoReturns DESC;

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
