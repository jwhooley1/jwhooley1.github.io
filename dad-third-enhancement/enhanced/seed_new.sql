-- Spaces are removed from SKU before insert. BAS-48-1 C is stored as BAS-48-1C.
INSERT INTO Products (SKU, Description) VALUES
    ('BAS-48-1C', 'Basic Switch 48 port'),
    ('ENT-48-10F', 'Enterprise Switch 10GigE SFP+ 48 port'),
    ('ADV-48-10F', 'Advanced Switch 10 GigE Copper/Fiber 44 port copper 4 port fiber'),
    ('ADV-24-10C', 'Advanced Switch 10GigE Copper 24 port'),
    ('ENT-24-10F', 'Enterprise Switch 10GigE SFP+ 24 Port'),
    ('ENT-48-40F', 'Enterprise Switch 48 port'),
    ('BAS-08-1C', 'Basic Switch 8 port');

INSERT INTO Customers (CustomerID, FirstName, LastName, Street, City, StateCode, ZipCode, Telephone) VALUES
    (1, 'Ann', 'Cho', '1 Main St', 'Framingham', 'Massachusetts', '01701', '508-555-0101'),
    (2, 'Bob', 'Lee', '2 Main St', 'Framingham', 'MA', '01702', '508-555-0102'),
    (3, 'Cara', 'Diaz', '3 Oak St', 'Woonsocket', 'Rhode Island', '02895', '401-555-0103'),
    (4, 'Dan', 'Ortiz', '4 Pine St', 'Seattle', 'Washington', '98101', '206-555-0104'),
    (5, 'Eve', 'Park', '5 Elm St', 'Portland', 'Oregon', '97201', '503-555-0105'),
    (6, 'Finn', 'Cole', '6 Ash St', 'Boise', 'Idaho', '83702', '208-555-0106'),
    (7, 'Gina', 'Moss', '7 Hill St', 'Arlington', 'Virginia', '22201', '703-555-0107'),
    (8, 'Hal', 'Nguyen', '8 Bay St', 'Boston', 'Massachusetts', '02108', '617-555-0108');

INSERT INTO Orders (OrderID, CustomerID, SKU) VALUES
    (5001, 1, 'BAS-48-1C'),
    (5002, 2, 'BAS-48-1C'),
    (5175, 3, 'ENT-48-10F'),
    (5004, 4, 'ADV-48-10F'),
    (5005, 5, 'ADV-24-10C'),
    (5006, 6, 'ENT-24-10F'),
    (5007, 7, 'ENT-48-40F'),
    (5008, 8, 'BAS-08-1C');

INSERT INTO RMA (RMAID, OrderID, Step, Status, Reason) VALUES
    (1, 5001, 'Received', 'Pending', 'Other'),
    (2, 5002, 'Received', 'Pending', 'Other'),
    (3, 5175, 'Awaiting customer Documentation', 'Pending', 'Other'),
    (4, 5004, 'Received', 'Pending', 'Other'),
    (5, 5005, 'Received', 'Pending', 'Other'),
    (6, 5006, 'Received', 'Pending', 'Rejected'),
    (7, 5007, 'Received', 'Complete', 'Other');
