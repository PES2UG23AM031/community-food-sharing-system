-- Triggers, Stored Function, Stored Procedures, and Analytical Queries
-- Community Food Sharing System (UE22CS351A - DBMS)

USE CommunityFoodSharing;

-- =========================================================
-- TRIGGERS (3)
-- =========================================================

DELIMITER //

-- 1. Prevent insertion of expired food items
CREATE TRIGGER prevent_expired_food
BEFORE INSERT ON FoodItem
FOR EACH ROW
BEGIN
    IF NEW.ExpDate < CURDATE() THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot insert expired food item!';
    END IF;
END //

-- 2. Log deleted feedback records (audit backup)
CREATE TRIGGER log_deleted_feedback
BEFORE DELETE ON Feedback
FOR EACH ROW
BEGIN
    INSERT INTO FeedbackLog (FBID, Rating, Comments, DeletedOn)
    VALUES (OLD.FBID, OLD.Rating, OLD.Comments, NOW());
END //

-- 3. Auto-reduce stock when a donation is approved
CREATE TRIGGER trg_reduce_food_after_donation
AFTER UPDATE ON Donation
FOR EACH ROW
BEGIN
    IF NEW.Status = 'Approved' AND OLD.Status <> 'Approved' THEN
        UPDATE FoodItem
        SET Quantity = GREATEST(Quantity - 1, 0)
        WHERE Food_ID = NEW.Donation_ID;
    END IF;
END //

-- =========================================================
-- STORED FUNCTION (1)
-- =========================================================

CREATE FUNCTION get_user_full_name(uid INT)
RETURNS VARCHAR(150)
DETERMINISTIC
BEGIN
    DECLARE fullname VARCHAR(150);
    SELECT CONCAT(Fname, ' ', Lname) INTO fullname
    FROM User
    WHERE U_ID = uid;
    RETURN fullname;
END //

-- =========================================================
-- STORED PROCEDURES (2)
-- =========================================================

-- 1. Update donation approval status
CREATE PROCEDURE update_donation_status(
    IN donation_id INT,
    IN new_status VARCHAR(20)
)
BEGIN
    UPDATE Donation
    SET Status = new_status
    WHERE Donation_ID = donation_id;

    SELECT 'Donation status updated successfully!' AS message;
END //

-- 2. Register a new user with duplicate phone-number protection
CREATE PROCEDURE register_user(
    IN fname VARCHAR(50),
    IN lname VARCHAR(50),
    IN phone VARCHAR(15),
    IN dob DATE
)
BEGIN
    IF EXISTS (SELECT 1 FROM User WHERE Phone = phone) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Phone number already registered!';
    END IF;

    INSERT INTO User (U_ID, Fname, Lname, Phone, DOB)
    SELECT IFNULL(MAX(U_ID), 0) + 1, fname, lname, phone, dob
    FROM User;
END //

DELIMITER ;

-- =========================================================
-- SAMPLE ANALYTICAL QUERIES
-- =========================================================

-- Nested query: food items expiring earlier than the average expiry date
SELECT Food_ID, Name, Quantity, ExpDate
FROM FoodItem
WHERE ExpDate < (
    SELECT AVG(ExpDate)
    FROM FoodItem
);

-- Join query: donations with donor name and location
SELECT
    d.Donation_ID,
    u.Fname AS Donor_Name,
    l.City AS Location,
    d.Date,
    d.Status
FROM Donation d
JOIN User u ON d.U_ID = u.U_ID
JOIN Location l ON d.Loc_ID = l.Loc_ID
ORDER BY d.Date DESC;

-- Aggregate query: total donations per community
SELECT
    c.Name AS Community_Name,
    COUNT(d.Donation_ID) AS Total_Donations
FROM Community c
JOIN BelongsTo b ON c.C_ID = b.C_ID
JOIN Donation d ON d.U_ID = b.U_ID
GROUP BY c.C_ID, c.Name;
