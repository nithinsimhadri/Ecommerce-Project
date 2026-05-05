-- MySQL dump 10.13  Distrib 8.0.41, for Win64 (x86_64)
--
-- Host: localhost    Database: ecommy
-- ------------------------------------------------------
-- Server version	8.0.41

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admindata`
--

DROP TABLE IF EXISTS `admindata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admindata` (
  `adminemail` varchar(50) NOT NULL,
  `adminname` varchar(50) NOT NULL,
  `password` varbinary(255) DEFAULT NULL,
  `address` text NOT NULL,
  `agree` enum('on','off') DEFAULT NULL,
  `dp` varchar(20) DEFAULT NULL,
  `ph_no` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`adminemail`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admindata`
--

LOCK TABLES `admindata` WRITE;
/*!40000 ALTER TABLE `admindata` DISABLE KEYS */;
INSERT INTO `admindata` VALUES ('mr.srinathgatti13@gmail.com','SRINATHurt',_binary '$2b$12$Rhxu1FTQya0fi0UiF6Ev3uWwxJI33cXbzILbbKnDtVXGFPCNQ.qhq','vijayawadan132','on','Q7hW6b.png','dffsdfsdfdsfas');
/*!40000 ALTER TABLE `admindata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `items`
--

DROP TABLE IF EXISTS `items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `items` (
  `itemid` binary(16) NOT NULL,
  `itemname` varchar(255) DEFAULT NULL,
  `description` varchar(255) DEFAULT NULL,
  `category` enum('Home appliences','Electronics','Fashion','Grocery','sports') DEFAULT NULL,
  `price` decimal(10,2) DEFAULT NULL,
  `quantity` int unsigned NOT NULL DEFAULT '1',
  `added_by` varchar(50) DEFAULT NULL,
  `create_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `imagename` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`itemid`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `items_ibfk_1` FOREIGN KEY (`added_by`) REFERENCES `admindata` (`adminemail`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `items`
--

LOCK TABLES `items` WRITE;
/*!40000 ALTER TABLE `items` DISABLE KEYS */;
INSERT INTO `items` VALUES (_binary '	´@z\Á\á7t\Ê\‚(\„\Á','dsagdsa','hello','sports',100.00,3,'mr.srinathgatti13@gmail.com','2025-08-23 11:34:32','I9jU3w.png'),(_binary '\n\œ]\˜\·\á7t\Ê\‚(\„\Á','france','sdfasf','Electronics',5.00,2,'mr.srinathgatti13@gmail.com','2025-08-23 10:51:37','D4zB9v.png'),(_binary 'XŸ£/\„\á7t\Ê\‚(\„\Á','france','sdfasf','Electronics',5.00,2,'mr.srinathgatti13@gmail.com','2025-08-23 11:08:07','T3iJ4r.png'),(_binary 'õ£\Ì\'\„\á7t\Ê\‚(\„\Á','sdjjabsdkf','sdfasdf','Home appliences',3.00,3,'mr.srinathgatti13@gmail.com','2025-08-23 11:09:59','Z4dO8d.png'),(_binary '≈Ü5±wI\Ç4t\Ê\‚(\„\Á','fdsghfd','fg','Electronics',2.00,1,'mr.srinathgatti13@gmail.com','2025-08-12 12:28:37','C3aD3t.png'),(_binary '\…\Ó\ÿ\‡\á7t\Ê\‚(\„\Á','jffk','sdfasdgsdfagsdgasd','Home appliences',100.00,1,'mr.srinathgatti13@gmail.com','2025-08-23 10:49:48','V0tZ5f.png'),(_binary '\€¡ù6\‡\á7t\Ê\‚(\„\Á','italy','789','Home appliences',200.00,1,'mr.srinathgatti13@gmail.com','2025-08-23 10:50:18','P2fN1i.png'),(_binary '\¸˝C\‡\á7t\Ê\‚(\„\Á','paris','sdfsadfsd','Electronics',4.00,1,'mr.srinathgatti13@gmail.com','2025-08-23 10:50:54','Z7rS5t.png');
/*!40000 ALTER TABLE `items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `orderid` varchar(50) NOT NULL,
  `order_name` longtext,
  `total_amount` decimal(20,4) DEFAULT NULL,
  `quantity` int unsigned DEFAULT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `payment_by` binary(16) DEFAULT NULL,
  `order_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`orderid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES ('order_RCE2n0fkdJZT1k','dsagdsa',10000.0000,1,_binary '	´@z\Á\á7t\Ê\‚(\„\Á',_binary 'M\»t2~U\Ö0t\Ê\‚(\„\Á','2025-09-01 11:16:59');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reviews`
--

DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `reviewid` int unsigned NOT NULL AUTO_INCREMENT,
  `title` text,
  `reviewtxt` longtext,
  `rating` enum('1','2','3','4','5') DEFAULT NULL,
  `itemid` binary(16) DEFAULT NULL,
  `reviewby` binary(16) DEFAULT NULL,
  `reviewed_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`reviewid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reviews`
--

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `userid` binary(16) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `address` text,
  `gender` enum('male','female') DEFAULT NULL,
  `password` varbinary(255) NOT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `useremail` (`useremail`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (_binary 'M\»t2~U\Ö0t\Ê\‚(\„\Á','SRINATH','mr.srinathgatti13@gmail.com','vijayawada','male',_binary '$2b$12$TGTLuUObnxZrdPiV7kgqVewwvhjMnDFFDbU3luqWYLb2Dqi4kniQK');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-09-02 11:13:17
