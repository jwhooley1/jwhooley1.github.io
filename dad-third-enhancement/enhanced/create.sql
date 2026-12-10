CREATE TABLE States (
    StateCode CHAR(2) PRIMARY KEY,
    StateName VARCHAR(20) NOT NULL UNIQUE,
    Region VARCHAR(12) NOT NULL,
    CHECK (length(StateCode) = 2),
    CHECK (Region IN ('Southeast', 'Northwest', 'Other'))
);

-- City stays on the customer. A zip can be written more than one way, and the reports group by state.
CREATE TABLE Customers (
    CustomerID INT PRIMARY KEY,
    FirstName VARCHAR(25) NOT NULL,
    LastName VARCHAR(25) NOT NULL,
    Street VARCHAR(50) NOT NULL,
    City VARCHAR(50) NOT NULL,
    StateCode CHAR(2) NOT NULL,
    ZipCode VARCHAR(10) NOT NULL,
    Telephone VARCHAR(15) NOT NULL,
    CHECK (length(ZipCode) BETWEEN 5 AND 10),
    FOREIGN KEY (StateCode) REFERENCES States (StateCode)
);

-- Spaces are removed from SKU before insert, so BAS-48-1 C and BAS-48-1C are one product.
-- Description is VARCHAR(80) because the ADV-48-10F text does not fit in VARCHAR(50).
CREATE TABLE Products (
    SKU VARCHAR(20) PRIMARY KEY,
    Description VARCHAR(80) NOT NULL
);

CREATE TABLE Orders (
    OrderID INT PRIMARY KEY,
    CustomerID INT NOT NULL,
    SKU VARCHAR(20) NOT NULL,
    FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID),
    FOREIGN KEY (SKU) REFERENCES Products (SKU)
);

-- Status and Reason stay free text. The screenshots only show Pending, Complete, and Rejected.
CREATE TABLE RMA (
    RMAID INT PRIMARY KEY,
    OrderID INT NOT NULL,
    Step VARCHAR(50) NOT NULL,
    Status VARCHAR(15) NOT NULL,
    Reason VARCHAR(15) NOT NULL,
    FOREIGN KEY (OrderID) REFERENCES Orders (OrderID)
);

-- The old Framingham filter walks every customer. This index reads the matching city and state, then idx_orders_customer reads those orders.
CREATE INDEX idx_customers_city_state ON Customers (City, StateCode);
CREATE INDEX idx_customers_state ON Customers (StateCode);
CREATE INDEX idx_orders_customer ON Orders (CustomerID);
CREATE INDEX idx_orders_sku ON Orders (SKU);
CREATE INDEX idx_rma_order ON RMA (OrderID);
CREATE INDEX idx_rma_reason ON RMA (Reason);

-- The full return report still reads every RMA row. The view keeps that query in one place and takes the description from Products.
CREATE VIEW ProductReturnRate AS
SELECT
    Products.SKU,
    Products.Description,
    COUNT(RMA.RMAID) AS ReturnCount,
    (SELECT COUNT(*) FROM RMA) AS TotalReturnCount,
    COUNT(RMA.RMAID) * 100.0 / (SELECT COUNT(*) FROM RMA) AS ReturnPercentage
FROM Products
JOIN Orders ON Orders.SKU = Products.SKU
JOIN RMA ON RMA.OrderID = Orders.OrderID
GROUP BY Products.SKU, Products.Description;
