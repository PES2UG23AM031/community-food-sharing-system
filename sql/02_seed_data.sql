INSERT INTO User (U_ID, Fname, Mname, Lname, Phone, DOB, ReferalID) VALUES
(1, 'Arjun', NULL, 'Sharma', '9876500001', '1998-05-11', NULL),
(2, 'Divya', 'G', 'Nair', '9876500002', '2000-07-25', 1),
(3, 'Meera', NULL, 'Joseph', '9876500003', '1999-01-15', 1),
(4, 'Kiran', NULL, 'Patel', '9876500004', '1997-03-20', 2),
(5, 'Rohit', NULL, 'Verma', '9876500005', '1995-10-10', 3);

INSERT INTO UserAuth (U_ID, Password) VALUES
(1, '$2b$12$placeholderhash111111111111111111'),
(2, '$2b$12$placeholderhash222222222222222222'),
(3, '$2b$12$placeholderhash333333333333333333'),
(4, '$2b$12$placeholderhash444444444444444444'),
(5, '$2b$12$placeholderhash555555555555555555');

INSERT INTO Community (C_ID, Name, Description) VALUES
(101, 'Helping Hands', 'Donor community for food sharing'),
(102, 'Grace Shelter', 'Receiver institution supporting elderly'),
(103, 'Sunlight Care', 'Donor community for public food drives'),
(104, 'Hope Orphanage', 'Receiver institution for children'),
(105, 'Food4All', 'Donor group collecting surplus meals');

INSERT INTO BelongsTo (C_ID, U_ID, Role_in_Community) VALUES
(101, 1, 'Donor'),
(102, 2, 'Receiver'),
(103, 3, 'Donor'),
(104, 4, 'Receiver'),
(105, 5, 'Donor');

INSERT INTO UserPhone (U_ID, Phone) VALUES
(1, '9000000001'),
(2, '9000000002'),
(3, '9000000003'),
(4, '9000000004'),
(5, '9000000005');

INSERT INTO Location (Loc_ID, City, Pin) VALUES
(201, 'Bangalore', '560001'),
(202, 'Chennai', '600001'),
(203, 'Hyderabad', '500001'),
(204, 'Mumbai', '400001'),
(205, 'Delhi', '110001');

INSERT INTO Event (Eno, Name, Date, Description, Loc_ID) VALUES
(301, 'Food Drive', '2025-11-10', 'Bulk cooked food donation', 201),
(302, 'Meal Pack Distribution', '2025-11-12', 'Dry ration distribution', 202),
(303, 'Community Feast', '2025-11-15', 'Open meal serving event', 203),
(304, 'Winter Feeding', '2025-11-18', 'Blanket + meal kits', 204),
(305, 'City Share', '2025-11-20', 'Donor to receiver event', 205);

INSERT INTO FoodItem (Food_ID, Name, Type, Quantity, ExpDate) VALUES
(401, 'Rice Bags', 'Grain', 50, '2026-01-10'),
(402, 'Dal Packets', 'Grain', 40, '2026-02-15'),
(403, 'Milk Cartons', 'Dairy', 30, '2025-12-30'),
(404, 'Bread Loaves', 'Bakery', 20, '2025-12-20'),
(405, 'Apple Crates', 'Fruit', 25, '2025-12-05');

INSERT INTO EventFoodItemAssociation (Eno, Food_ID, C_ID) VALUES
(301, 401, 101),
(302, 402, 103),
(303, 403, 101),
(304, 404, 105),
(305, 405, 103);

INSERT INTO Donation (Donation_ID, U_ID, Loc_ID, Date, Status) VALUES
(501, 1, 201, '2025-11-10', 'Approved'),
(502, 3, 203, '2025-11-12', 'Pending'),
(503, 5, 205, '2025-11-15', 'Approved'),
(504, 1, 204, '2025-11-18', 'Rejected'),
(505, 3, 202, '2025-11-20', 'Approved');

INSERT INTO Donates (U_ID, Donation_ID, Loc_ID) VALUES
(1, 501, 201),
(3, 502, 203),
(5, 503, 205),
(1, 504, 204),
(3, 505, 202);

INSERT INTO Request (Rq_ID, Date, Status, U_ID, C_ID) VALUES
(601, '2025-11-11', 'Pending', 2, 101),
(602, '2025-11-13', 'Approved', 4, 103),
(603, '2025-11-14', 'Rejected', 2, 105),
(604, '2025-11-16', 'Pending', 4, 101),
(605, '2025-11-19', 'Approved', 2, 103);


INSERT INTO Feedback (FBID, Rating, Comments, U_ID, C_ID) VALUES
(701, 5, 'Very helpful service!', 2, 101),
(702, 4, 'Good supply, delivered on time.', 4, 103),
(703, 3, 'Quantity was less than expected.', 2, 105),
(704, 5, 'Excellent initiative!', 4, 101),
(705, 4, 'Supportive community.', 2, 103);




