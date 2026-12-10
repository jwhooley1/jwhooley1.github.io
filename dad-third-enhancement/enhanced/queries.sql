SELECT COUNT(*)
FROM Orders
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
WHERE Customers.City = 'Framingham'
  AND Customers.StateCode = 'MA';

SELECT SKU, ReturnCount, ReturnPercentage
FROM ProductReturnRate
ORDER BY ReturnPercentage DESC;

SELECT COUNT(*) AS ReturnCount, Orders.SKU
FROM Orders
INNER JOIN RMA ON Orders.OrderID = RMA.OrderID
INNER JOIN Customers ON Orders.CustomerID = Customers.CustomerID
INNER JOIN States ON Customers.StateCode = States.StateCode
WHERE States.Region = 'Northwest'
GROUP BY Orders.SKU
ORDER BY ReturnCount DESC
LIMIT 3;
