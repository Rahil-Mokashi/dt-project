BEGIN TRANSACTION;
CREATE TABLE audit (
  n INTEGER PRIMARY KEY, ts TEXT NOT NULL, case_id TEXT, customer TEXT, event TEXT NOT NULL,
  result TEXT, actor TEXT, detail TEXT, amount INTEGER
);
INSERT INTO "audit" VALUES(1,'2026-10-24 11:15:00','SP-1189','Meera J.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(2,'2026-10-24 11:17:00','SP-1189','Meera J.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(3,'2026-10-24 11:18:00','SP-1189','Meera J.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(4,'2026-10-25 09:30:00','SP-2604','Arjun M.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 14)',199);
INSERT INTO "audit" VALUES(5,'2026-10-25 09:32:00','SP-2604','Arjun M.','CLASSIFIED','—','Agent','code 14 → INVALID_ACCOUNT (hard)',NULL);
INSERT INTO "audit" VALUES(6,'2026-10-25 09:33:00','SP-2604','Arjun M.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Ask for a new payment method',NULL);
INSERT INTO "audit" VALUES(7,'2026-10-25 09:50:00','SP-2604','Arjun M.','MSG_SENT','PASS 6/6','Owner','WhatsApp sent (simulated)',NULL);
INSERT INTO "audit" VALUES(8,'2026-10-25 10:10:00','SP-2604','Arjun M.','MSG_SENT','PASS 6/6','Owner','WhatsApp sent (simulated)',NULL);
INSERT INTO "audit" VALUES(9,'2026-10-25 10:30:00','SP-2604','Arjun M.','MSG_SENT','PASS 6/6','Owner','WhatsApp sent (simulated)',NULL);
INSERT INTO "audit" VALUES(10,'2026-10-26 10:00:00','SP-3103','Pranav T.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(11,'2026-10-26 10:02:00','SP-3806','Tanvi J.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(12,'2026-10-26 10:02:00','SP-3103','Pranav T.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(13,'2026-10-26 10:03:00','SP-3103','Pranav T.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(14,'2026-10-26 10:04:00','SP-3806','Tanvi J.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(15,'2026-10-26 10:04:00','SP-3103','Pranav T.','RETRY_SCHEDULED','—','System','ANALYSED → ACTION_TAKEN: silent retry scheduled, no message sent',NULL);
INSERT INTO "audit" VALUES(16,'2026-10-26 10:05:00','SP-0388','Anjali D.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(17,'2026-10-26 10:05:00','SP-3806','Tanvi J.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(18,'2026-10-26 10:07:00','SP-0388','Anjali D.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(19,'2026-10-26 10:08:00','SP-0388','Anjali D.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(20,'2026-10-26 10:22:00','SP-3806','Tanvi J.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(21,'2026-10-26 10:24:00','SP-3806','Tanvi J.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(22,'2026-10-26 10:25:00','SP-3806','Tanvi J.','RETRY_SCHEDULED','—','System','Retry scheduled 29 Oct, 10:00 AM',NULL);
INSERT INTO "audit" VALUES(23,'2026-10-26 10:42:00','SP-1861','Varun S.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(24,'2026-10-26 10:44:00','SP-1861','Varun S.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(25,'2026-10-26 10:45:00','SP-1861','Varun S.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Card-update link, with thanks',NULL);
INSERT INTO "audit" VALUES(26,'2026-10-26 11:02:00','SP-1861','Varun S.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(27,'2026-10-26 11:04:00','SP-1861','Varun S.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(28,'2026-10-26 11:33:00','SP-2460','Neha G.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(29,'2026-10-26 11:35:00','SP-2460','Neha G.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(30,'2026-10-26 11:36:00','SP-2460','Neha G.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(31,'2026-10-26 11:37:00','SP-2460','Neha G.','RETRY_SCHEDULED','—','System','ANALYSED → ACTION_TAKEN: silent retry scheduled, no message sent',NULL);
INSERT INTO "audit" VALUES(32,'2026-10-26 11:41:00','SP-3515','Sameer J.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(33,'2026-10-26 11:43:00','SP-3515','Sameer J.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(34,'2026-10-26 11:44:00','SP-3515','Sameer J.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(35,'2026-10-26 11:46:00','SP-3515','Sameer J.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(36,'2026-10-26 12:19:00','SP-2030','Gaurav M.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 91)',499);
INSERT INTO "audit" VALUES(37,'2026-10-26 12:21:00','SP-2030','Gaurav M.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(38,'2026-10-26 12:22:00','SP-2030','Gaurav M.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(39,'2026-10-26 12:23:00','SP-2030','Gaurav M.','RETRY_SCHEDULED','—','System','ANALYSED → ACTION_TAKEN: silent retry scheduled, no message sent',NULL);
INSERT INTO "audit" VALUES(40,'2026-10-26 12:45:00','SP-3782','Nikhil S.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 54)',499);
INSERT INTO "audit" VALUES(41,'2026-10-26 12:47:00','SP-3782','Nikhil S.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(42,'2026-10-26 12:48:00','SP-3782','Nikhil S.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Card-update link, with thanks',NULL);
INSERT INTO "audit" VALUES(43,'2026-10-26 12:55:00','SP-3008','Siddharth P.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 54)',499);
INSERT INTO "audit" VALUES(44,'2026-10-26 12:57:00','SP-3008','Siddharth P.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(45,'2026-10-26 12:58:00','SP-3008','Siddharth P.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Card-update link, with thanks',NULL);
INSERT INTO "audit" VALUES(46,'2026-10-26 13:05:00','SP-3782','Nikhil S.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(47,'2026-10-26 13:07:00','SP-3782','Nikhil S.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(48,'2026-10-26 13:13:00','SP-2287','Tara P.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(49,'2026-10-26 13:15:00','SP-3008','Siddharth P.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(50,'2026-10-26 13:15:00','SP-2287','Tara P.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(51,'2026-10-26 13:16:00','SP-2287','Tara P.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Fast card-update link',NULL);
INSERT INTO "audit" VALUES(52,'2026-10-26 13:17:00','SP-3008','Siddharth P.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(53,'2026-10-26 13:19:00','SP-2806','Rajat P.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(54,'2026-10-26 13:21:00','SP-2806','Rajat P.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(55,'2026-10-26 13:22:00','SP-2806','Rajat P.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(56,'2026-10-26 13:24:00','SP-2806','Rajat P.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(57,'2026-10-26 13:29:00','SP-3058','Manish A.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 62)',499);
INSERT INTO "audit" VALUES(58,'2026-10-26 13:30:00','SP-1330','Omkar H.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(59,'2026-10-26 13:31:00','SP-3058','Manish A.','CLASSIFIED','—','Agent','code 62 → FRAUD_HOLD (hard)',NULL);
INSERT INTO "audit" VALUES(60,'2026-10-26 13:32:00','SP-3058','Manish A.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Escalate to a human, no contact',NULL);
INSERT INTO "audit" VALUES(61,'2026-10-26 13:32:00','SP-1330','Omkar H.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(62,'2026-10-26 13:33:00','SP-3058','Manish A.','ESCALATED','—','Agent','ANALYSED → ESCALATED: fraud hold: human review, never auto-retried',NULL);
INSERT INTO "audit" VALUES(63,'2026-10-26 13:33:00','SP-1330','Omkar H.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(64,'2026-10-26 13:33:00','SP-1401','Akash S.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(65,'2026-10-26 13:33:00','SP-2287','Tara P.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(66,'2026-10-26 13:35:00','SP-1330','Omkar H.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(67,'2026-10-26 13:35:00','SP-1401','Akash S.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(68,'2026-10-26 13:35:00','SP-2287','Tara P.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(69,'2026-10-26 13:36:00','SP-1401','Akash S.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(70,'2026-10-26 13:53:00','SP-1401','Akash S.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(71,'2026-10-26 13:55:00','SP-1401','Akash S.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(72,'2026-10-26 13:56:00','SP-1401','Akash S.','RETRY_SCHEDULED','—','System','Retry scheduled 1 Nov, 10:00 AM',NULL);
INSERT INTO "audit" VALUES(73,'2026-10-27 09:05:00','SP-3279','Harsh J.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(74,'2026-10-27 09:06:00','SP-1010','Ishaan S.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 54)',499);
INSERT INTO "audit" VALUES(75,'2026-10-27 09:07:00','SP-3279','Harsh J.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(76,'2026-10-27 09:08:00','SP-3279','Harsh J.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Fast card-update link',NULL);
INSERT INTO "audit" VALUES(77,'2026-10-27 09:08:00','SP-1010','Ishaan S.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(78,'2026-10-27 09:09:00','SP-1010','Ishaan S.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Card-update link, with thanks',NULL);
INSERT INTO "audit" VALUES(79,'2026-10-27 09:11:00','SP-1010','Ishaan S.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(80,'2026-10-27 09:12:00','SP-1042','Priya S.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(81,'2026-10-27 09:14:00','SP-1042','Priya S.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(82,'2026-10-27 09:26:00','SP-3402','Ananya V.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 14)',199);
INSERT INTO "audit" VALUES(83,'2026-10-27 09:45:00','SP-3279','Harsh J.','RECOVERED','—','System','ACTION_TAKEN → RECOVERED: retry succeeded (simulated), amount matched',199);
INSERT INTO "audit" VALUES(84,'2026-10-27 10:18:00','SP-2308','Mohit S.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 62)',199);
INSERT INTO "audit" VALUES(85,'2026-10-27 10:20:00','SP-2308','Mohit S.','CLASSIFIED','—','Agent','code 62 → FRAUD_HOLD (hard)',NULL);
INSERT INTO "audit" VALUES(86,'2026-10-27 10:21:00','SP-2308','Mohit S.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Escalate to a human, no contact',NULL);
INSERT INTO "audit" VALUES(87,'2026-10-27 10:22:00','SP-2308','Mohit S.','ESCALATED','—','Agent','ANALYSED → ESCALATED: fraud hold: human review, never auto-retried',NULL);
INSERT INTO "audit" VALUES(88,'2026-10-27 10:33:00','SP-1982','Diya M.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(89,'2026-10-27 10:35:00','SP-1982','Diya M.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(90,'2026-10-27 10:36:00','SP-1982','Diya M.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(91,'2026-10-27 10:38:00','SP-1982','Diya M.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(92,'2026-10-27 11:06:00','SP-3545','Kunal P.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(93,'2026-10-27 11:08:00','SP-3545','Kunal P.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(94,'2026-10-27 11:09:00','SP-3545','Kunal P.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(95,'2026-10-27 11:09:00','SP-3345','Divya S.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(96,'2026-10-27 11:27:00','SP-2627','Aisha T.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(97,'2026-10-27 11:29:00','SP-1420','Deepak V.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(98,'2026-10-27 11:29:00','SP-2627','Aisha T.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(99,'2026-10-27 11:30:00','SP-2627','Aisha T.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Fast card-update link',NULL);
INSERT INTO "audit" VALUES(100,'2026-10-27 11:31:00','SP-1420','Deepak V.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(101,'2026-10-27 11:32:00','SP-1420','Deepak V.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Fast card-update link',NULL);
INSERT INTO "audit" VALUES(102,'2026-10-27 11:46:00','SP-3545','Kunal P.','RECOVERED','—','System','ACTION_TAKEN → RECOVERED: retry succeeded (simulated), amount matched',199);
INSERT INTO "audit" VALUES(103,'2026-10-27 11:47:00','SP-2627','Aisha T.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(104,'2026-10-27 11:49:00','SP-2627','Aisha T.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(105,'2026-10-27 11:58:00','SP-1453','Aarav H.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(106,'2026-10-27 11:59:00','SP-1420','Deepak V.','HARD_STOP','FLAG SET','Customer','customer replied STOP',NULL);
INSERT INTO "audit" VALUES(107,'2026-10-27 12:00:00','SP-1453','Aarav H.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(108,'2026-10-27 12:01:00','SP-1453','Aarav H.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Card-update link, with thanks',NULL);
INSERT INTO "audit" VALUES(109,'2026-10-27 12:03:00','SP-1453','Aarav H.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(110,'2026-10-27 12:04:00','SP-3461','Isha K.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(111,'2026-10-27 12:06:00','SP-3461','Isha K.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(112,'2026-10-27 12:07:00','SP-3461','Isha K.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(113,'2026-10-27 12:09:00','SP-1420','Deepak V.','BLOCKED','FAIL hard stop','System','Scheduled reminder suppressed: hard-stop flag set',NULL);
INSERT INTO "audit" VALUES(114,'2026-10-27 12:29:00','SP-3096','Amit H.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(115,'2026-10-27 12:31:00','SP-3096','Amit H.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(116,'2026-10-27 12:31:00','SP-2424','Swati H.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(117,'2026-10-27 12:32:00','SP-3096','Amit H.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(118,'2026-10-27 12:33:00','SP-2424','Swati H.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(119,'2026-10-27 12:34:00','SP-3461','Isha K.','HARD_STOP','FLAG SET','Owner','hard stop set by the owner',NULL);
INSERT INTO "audit" VALUES(120,'2026-10-27 12:34:00','SP-2424','Swati H.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(121,'2026-10-27 12:35:00','SP-2424','Swati H.','RETRY_SCHEDULED','—','System','ANALYSED → ACTION_TAKEN: silent retry scheduled, no message sent',NULL);
INSERT INTO "audit" VALUES(122,'2026-10-27 12:39:00','SP-3096','Amit H.','GATE_CHECK','FAIL retries 4/4','System','Pre-retry compliance check',NULL);
INSERT INTO "audit" VALUES(123,'2026-10-27 12:40:00','SP-3096','Amit H.','ESCALATED','FAIL retries 4/4','System','ACTION_TAKEN → ESCALATED: retry blocked (retries 4/4), next retry prevented',NULL);
INSERT INTO "audit" VALUES(124,'2026-10-27 13:10:00','SP-3311','Karan T.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(125,'2026-10-27 13:12:00','SP-3311','Karan T.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(126,'2026-10-27 13:13:00','SP-3311','Karan T.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Gentle reminder, retry in 3 days',NULL);
INSERT INTO "audit" VALUES(127,'2026-10-27 13:16:00','SP-1914','Kavya V.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 14)',199);
INSERT INTO "audit" VALUES(128,'2026-10-27 13:18:00','SP-1914','Kavya V.','CLASSIFIED','—','Agent','code 14 → INVALID_ACCOUNT (hard)',NULL);
INSERT INTO "audit" VALUES(129,'2026-10-27 13:19:00','SP-1914','Kavya V.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Ask for a new payment method',NULL);
INSERT INTO "audit" VALUES(130,'2026-10-27 13:39:00','SP-2176','Nisha B.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 14)',199);
INSERT INTO "audit" VALUES(131,'2026-10-27 13:41:00','SP-2176','Nisha B.','CLASSIFIED','—','Agent','code 14 → INVALID_ACCOUNT (hard)',NULL);
INSERT INTO "audit" VALUES(132,'2026-10-27 13:42:00','SP-3650','Ritu M.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(133,'2026-10-27 13:42:00','SP-2176','Nisha B.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Ask for a new payment method',NULL);
INSERT INTO "audit" VALUES(134,'2026-10-27 13:44:00','SP-3650','Ritu M.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(135,'2026-10-27 13:44:00','SP-2176','Nisha B.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(136,'2026-10-27 13:45:00','SP-3650','Ritu M.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(137,'2026-10-27 13:46:00','SP-1914','Kavya V.','HARD_STOP','FLAG SET','Owner','hard stop set by the owner',NULL);
INSERT INTO "audit" VALUES(138,'2026-10-27 14:12:00','SP-3650','Ritu M.','HARD_STOP','FLAG SET','Customer','customer replied STOP',NULL);
INSERT INTO "audit" VALUES(139,'2026-10-27 14:22:00','SP-3650','Ritu M.','BLOCKED','FAIL hard stop','System','Scheduled reminder suppressed: hard-stop flag set',NULL);
INSERT INTO "audit" VALUES(140,'2026-10-28 09:35:00','SP-1047','Yash N.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(141,'2026-10-28 09:37:00','SP-1047','Yash N.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(142,'2026-10-28 09:38:00','SP-1047','Yash N.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(143,'2026-10-28 09:40:00','SP-0915','Vikram R.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 59)',499);
INSERT INTO "audit" VALUES(144,'2026-10-28 09:42:00','SP-0915','Vikram R.','CLASSIFIED','—','Agent','code 59 → FRAUD_HOLD (hard)',NULL);
INSERT INTO "audit" VALUES(145,'2026-10-28 09:43:00','SP-0915','Vikram R.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Escalate to a human, no contact',NULL);
INSERT INTO "audit" VALUES(146,'2026-10-28 09:55:00','SP-1047','Yash N.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(147,'2026-10-28 09:57:00','SP-1047','Yash N.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(148,'2026-10-28 09:58:00','SP-1047','Yash N.','RETRY_SCHEDULED','—','System','Retry scheduled 1 Nov, 10:00 AM',NULL);
INSERT INTO "audit" VALUES(149,'2026-10-28 10:15:00','SP-2722','Rohan M.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(150,'2026-10-28 10:17:00','SP-2722','Rohan M.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(151,'2026-10-28 10:18:00','SP-2722','Rohan M.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(152,'2026-10-28 10:30:00','SP-1730','Sneha P.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(153,'2026-10-28 10:32:00','SP-1730','Sneha P.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(154,'2026-10-28 10:33:00','SP-1730','Sneha P.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(155,'2026-10-28 10:34:00','SP-1730','Sneha P.','RETRY_SCHEDULED','—','System','ANALYSED → ACTION_TAKEN: silent retry scheduled, no message sent',NULL);
INSERT INTO "audit" VALUES(156,'2026-10-28 10:34:00','SP-3992','Pooja S.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(157,'2026-10-28 10:38:00','SP-3010','Riya D.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(158,'2026-10-28 10:55:00','SP-2722','Rohan M.','RECOVERED','—','System','ACTION_TAKEN → RECOVERED: retry succeeded (simulated), amount matched',199);
INSERT INTO "audit" VALUES(159,'2026-10-28 11:26:00','SP-3612','Pallavi V.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 14)',199);
INSERT INTO "audit" VALUES(160,'2026-10-28 11:28:00','SP-3612','Pallavi V.','CLASSIFIED','—','Agent','code 14 → INVALID_ACCOUNT (hard)',NULL);
INSERT INTO "audit" VALUES(161,'2026-10-28 11:29:00','SP-2841','Shreya D.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 51)',499);
INSERT INTO "audit" VALUES(162,'2026-10-28 11:29:00','SP-3612','Pallavi V.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Ask for a new payment method',NULL);
INSERT INTO "audit" VALUES(163,'2026-10-28 11:31:00','SP-2841','Shreya D.','CLASSIFIED','—','Agent','code 51 → INSUFFICIENT_FUNDS (soft)',NULL);
INSERT INTO "audit" VALUES(164,'2026-10-28 11:32:00','SP-2841','Shreya D.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day',NULL);
INSERT INTO "audit" VALUES(165,'2026-10-28 11:35:00','SP-1487','Sakshi M.','FAILED','—','System','Renewal of ₹499 failed at the gateway (code 62)',499);
INSERT INTO "audit" VALUES(166,'2026-10-28 11:37:00','SP-1487','Sakshi M.','CLASSIFIED','—','Agent','code 62 → FRAUD_HOLD (hard)',NULL);
INSERT INTO "audit" VALUES(167,'2026-10-28 11:38:00','SP-1487','Sakshi M.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Escalate to a human, no contact',NULL);
INSERT INTO "audit" VALUES(168,'2026-10-28 11:39:00','SP-1487','Sakshi M.','ESCALATED','—','Agent','ANALYSED → ESCALATED: fraud hold: human review, never auto-retried',NULL);
INSERT INTO "audit" VALUES(169,'2026-10-28 11:46:00','SP-3612','Pallavi V.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(170,'2026-10-28 11:48:00','SP-3612','Pallavi V.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(171,'2026-10-28 11:49:00','SP-2841','Shreya D.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(172,'2026-10-28 11:51:00','SP-2841','Shreya D.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(173,'2026-10-28 11:52:00','SP-2841','Shreya D.','RETRY_SCHEDULED','—','System','Retry scheduled 1 Nov, 10:00 AM',NULL);
INSERT INTO "audit" VALUES(174,'2026-10-28 12:00:00','SP-2217','Rahul K.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(175,'2026-10-28 12:02:00','SP-2217','Rahul K.','CLASSIFIED','—','Agent','code 54 → EXPIRED_CARD (hard)',NULL);
INSERT INTO "audit" VALUES(176,'2026-10-28 12:03:00','SP-2217','Rahul K.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Fast card-update link',NULL);
INSERT INTO "audit" VALUES(177,'2026-10-28 12:20:00','SP-2217','Rahul K.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(178,'2026-10-28 13:36:00','SP-3243','Aditya A.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 51)',199);
INSERT INTO "audit" VALUES(179,'2026-10-28 13:40:00','SP-3021','Farhan Q.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 54)',199);
INSERT INTO "audit" VALUES(180,'2026-10-28 13:50:00','SP-2541','Mitali K.','FAILED','—','System','Renewal of ₹199 failed at the gateway (code 91)',199);
INSERT INTO "audit" VALUES(181,'2026-10-28 13:52:00','SP-2541','Mitali K.','CLASSIFIED','—','Agent','code 91 → BANK_TIMEOUT (soft)',NULL);
INSERT INTO "audit" VALUES(182,'2026-10-28 13:53:00','SP-2541','Mitali K.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Silent retry, no message',NULL);
INSERT INTO "audit" VALUES(183,'2026-10-28 13:54:00','SP-2541','Mitali K.','RETRY_SCHEDULED','—','System','ANALYSED → ACTION_TAKEN: silent retry scheduled, no message sent',NULL);
INSERT INTO "audit" VALUES(184,'2026-10-28 15:30:00','SP-0915','Vikram R.','ESCALATED','—','Agent','ANALYSED → ESCALATED: fraud hold (code 59), human review, never auto-retried',NULL);
INSERT INTO "audit" VALUES(185,'2026-10-28 16:44:00','SP-1189','Meera J.','RECOVERED','—','System','ACTION_TAKEN → RECOVERED: retry succeeded (simulated), ₹499 matched to invoice',499);
INSERT INTO "audit" VALUES(186,'2026-10-28 19:02:00','SP-0388','Anjali D.','HARD_STOP','FLAG SET','Customer','ACTION_TAKEN → HARD_STOP: customer replied STOP; confirmation HS-0388-2810',NULL);
INSERT INTO "audit" VALUES(187,'2026-10-28 21:12:00','SP-1730','Sneha P.','DEFERRED','FAIL hours','System','Retry blocked outside 9 AM–8 PM IST (21:12); moved to 29 Oct 09:00',NULL);
INSERT INTO "audit" VALUES(188,'2026-10-29 09:41:00','SP-2217','Rahul K.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: card-update link sent on WhatsApp (simulated)',NULL);
INSERT INTO "audit" VALUES(189,'2026-10-29 10:05:00','SP-3311','Karan T.','BLOCKED','FAIL DND','System','Number on DND: no WhatsApp/SMS, PayTrack status only',NULL);
INSERT INTO "audit" VALUES(190,'2026-10-29 11:30:00','SP-2604','Arjun M.','ESCALATED','FAIL contact 3/3','System','ANALYSED → ESCALATED: message blocked (contact 3/3), 4th contact prevented',NULL);
INSERT INTO "audit" VALUES(191,'2026-10-29 12:00:00','SP-0388','Anjali D.','BLOCKED','FAIL hard stop','System','Scheduled reminder suppressed: hard-stop flag set',NULL);
INSERT INTO "audit" VALUES(192,'2026-10-29 14:19:00','SP-1042','Priya S.','STRATEGY','—','Agent','FAILED → ANALYSED: strategy: Reassure, then retry on salary day; message drafted',NULL);
INSERT INTO "audit" VALUES(193,'2026-10-29 14:20:06','SP-1042','Priya S.','GATE_CHECK','PASS 6/6','System','Pre-approval compliance check',NULL);
INSERT INTO "audit" VALUES(194,'2026-10-29 14:20:33','SP-2806','Rajat P.','GATE_CHECK','PASS 6/6','System','Pre-send compliance check',NULL);
INSERT INTO "audit" VALUES(195,'2026-10-29 14:20:33','SP-2806','Rajat P.','MSG_SENT','PASS 6/6','Owner','ANALYSED → ACTION_TAKEN: WhatsApp message sent (simulated)',NULL);
INSERT INTO "audit" VALUES(196,'2026-10-29 14:20:33','SP-2806','Rajat P.','RETRY_SCHEDULED','—','System','Retry scheduled 1 Nov, 10:00 AM',NULL);
INSERT INTO "audit" VALUES(197,'2026-10-29 14:20:33','SP-1982','Diya M.','RECOVERED','—','Customer','ANALYSED → RECOVERED: customer paid on PayTrack (simulated), amount matched',499);
CREATE TABLE cases (
  id TEXT PRIMARY KEY, name TEXT, tier TEXT, tenure INTEGER, amount INTEGER, status TEXT,
  decline_code INTEGER, failure_type TEXT, fail_at TEXT,
  contacts INTEGER DEFAULT 0, retries INTEGER DEFAULT 0, access_until TEXT, on_time TEXT,
  opt_in INTEGER DEFAULT 1, consent_withdrawn_at TEXT, dnd INTEGER DEFAULT 0,
  hard_stop INTEGER DEFAULT 0, blocked_reason TEXT, message TEXT, message_source TEXT,
  next_retry_at TEXT, deferred_until TEXT, pause_until TEXT, confirmation_id TEXT,
  recovered_at TEXT, recovered_amount INTEGER DEFAULT 0
);
INSERT INTO "cases" VALUES('SP-1042','Priya S.','Premium',14,499,'ANALYSED',51,'INSUFFICIENT_FUNDS','2026-10-27 09:12:00',0,0,'2026-11-03','13/13',1,NULL,0,0,NULL,'Hi Priya, thank you for learning with StudyPro for 14 months.
Your ₹499 Premium renewal on 27 Oct didn''t go through because of a low balance. It happens, and your access is safe until 3 Nov.
We''ll try once more on 1 Nov. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/1042
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-0915','Vikram R.','Premium',22,499,'ESCALATED',59,'FRAUD_HOLD','2026-10-28 09:40:00',0,0,'2026-11-04','21/21',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2604','Arjun M.','Basic',3,199,'ESCALATED',14,'INVALID_ACCOUNT','2026-10-25 09:30:00',3,2,'2026-11-01','2/2',1,NULL,0,0,'CONTACT_CAP',NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2217','Rahul K.','Basic',1,199,'ACTION_TAKEN',54,'EXPIRED_CARD','2026-10-28 12:00:00',1,0,'2026-11-04','First billing cycle',1,NULL,0,0,NULL,'Hi Rahul, thank you for learning with StudyPro for 1 month.
Your ₹199 Basic renewal on 28 Oct didn''t go through because your card has expired. It happens, and your access is safe until 4 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/2217
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1730','Sneha P.','Basic',7,199,'ACTION_TAKEN',91,'BANK_TIMEOUT','2026-10-28 10:30:00',0,1,'2026-11-04','6/6',1,NULL,0,0,NULL,NULL,NULL,'2026-10-29 16:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3311','Karan T.','Basic',5,199,'ANALYSED',51,'INSUFFICIENT_FUNDS','2026-10-27 13:10:00',0,0,'2026-11-03','4/4',1,NULL,1,0,'DND','Hi Karan, thank you for learning with StudyPro for 5 months.
Your ₹199 Basic renewal on 27 Oct didn''t go through because of a low balance. It happens, and your access is safe until 3 Nov.
We''ll try once more on 30 Oct. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/3311
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3021','Farhan Q.','Basic',2,199,'FAILED',54,NULL,'2026-10-28 13:40:00',0,0,'2026-11-04','1/1',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-0388','Anjali D.','Premium',9,499,'HARD_STOP',51,'INSUFFICIENT_FUNDS','2026-10-26 10:05:00',0,0,'2026-10-31','8/8',1,'2026-10-28 19:02:00',0,1,'HARD_STOP',NULL,NULL,NULL,NULL,NULL,'HS-0388-2810',NULL,0);
INSERT INTO "cases" VALUES('SP-1189','Meera J.','Premium',11,499,'RECOVERED',51,'INSUFFICIENT_FUNDS','2026-10-24 11:15:00',0,0,'2026-10-31','10/10',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-10-28 16:44:00',499);
INSERT INTO "cases" VALUES('SP-1487','Sakshi M.','Premium',18,499,'ESCALATED',62,'FRAUD_HOLD','2026-10-28 11:35:00',0,0,'2026-11-04','17/17',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2308','Mohit S.','Basic',7,199,'ESCALATED',62,'FRAUD_HOLD','2026-10-27 10:18:00',0,0,'2026-11-03','6/6',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3058','Manish A.','Premium',7,499,'ESCALATED',62,'FRAUD_HOLD','2026-10-26 13:29:00',0,0,'2026-11-02','6/6',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3096','Amit H.','Basic',4,199,'ESCALATED',51,'INSUFFICIENT_FUNDS','2026-10-27 12:29:00',2,4,'2026-11-03','3/3',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3650','Ritu M.','Premium',21,499,'HARD_STOP',51,'INSUFFICIENT_FUNDS','2026-10-27 13:42:00',0,0,'2026-11-03','20/20',1,'2026-10-27 14:12:00',0,1,'HARD_STOP',NULL,NULL,NULL,NULL,NULL,'HS-3650-2710',NULL,0);
INSERT INTO "cases" VALUES('SP-1420','Deepak V.','Basic',1,199,'HARD_STOP',54,'EXPIRED_CARD','2026-10-27 11:29:00',0,0,'2026-11-03','First billing cycle',1,'2026-10-27 11:59:00',0,1,'HARD_STOP',NULL,NULL,NULL,NULL,NULL,'HS-1420-2710',NULL,0);
INSERT INTO "cases" VALUES('SP-1914','Kavya V.','Basic',2,199,'HARD_STOP',14,'INVALID_ACCOUNT','2026-10-27 13:16:00',0,0,'2026-11-03','1/1',1,NULL,0,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3461','Isha K.','Basic',3,199,'HARD_STOP',51,'INSUFFICIENT_FUNDS','2026-10-27 12:04:00',0,0,'2026-11-03','2/2',1,NULL,0,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3545','Kunal P.','Basic',5,199,'RECOVERED',51,'INSUFFICIENT_FUNDS','2026-10-27 11:06:00',0,0,'2026-11-03','4/4',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-10-26 15:54:00',199);
INSERT INTO "cases" VALUES('SP-3279','Harsh J.','Basic',3,199,'RECOVERED',54,'EXPIRED_CARD','2026-10-27 09:05:00',0,0,'2026-11-03','2/2',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-10-26 13:37:00',199);
INSERT INTO "cases" VALUES('SP-2722','Rohan M.','Basic',2,199,'RECOVERED',91,'BANK_TIMEOUT','2026-10-28 10:15:00',0,0,'2026-11-04','1/1',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-10-26 14:02:00',199);
INSERT INTO "cases" VALUES('SP-3345','Divya S.','Premium',23,499,'FAILED',51,NULL,'2026-10-27 11:09:00',0,0,'2026-11-03','22/22',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3243','Aditya A.','Basic',6,199,'FAILED',51,NULL,'2026-10-28 13:36:00',0,0,'2026-11-04','5/5',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3992','Pooja S.','Basic',8,199,'FAILED',54,NULL,'2026-10-28 10:34:00',0,0,'2026-11-04','7/7',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3010','Riya D.','Basic',8,199,'FAILED',91,NULL,'2026-10-28 10:38:00',0,0,'2026-11-04','7/7',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3402','Ananya V.','Basic',9,199,'FAILED',14,NULL,'2026-10-27 09:26:00',0,0,'2026-11-03','8/8',1,NULL,0,0,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2806','Rajat P.','Premium',11,499,'ACTION_TAKEN',51,'INSUFFICIENT_FUNDS','2026-10-26 13:19:00',1,0,'2026-11-02','10/10',1,NULL,0,0,NULL,'Hi Rajat, thank you for learning with StudyPro for 11 months.
Your ₹499 Premium renewal on 26 Oct didn''t go through because of a low balance. It happens, and your access is safe until 2 Nov.
We''ll try once more on 1 Nov. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/2806
Reply STOP to stop all reminders.','template','2026-11-01 10:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1982','Diya M.','Premium',19,499,'RECOVERED',51,'INSUFFICIENT_FUNDS','2026-10-27 10:33:00',0,0,'2026-11-03','18/18',1,NULL,0,0,NULL,'Hi Diya, thank you for learning with StudyPro for 19 months.
Your ₹499 Premium renewal on 27 Oct didn''t go through because of a low balance. It happens, and your access is safe until 3 Nov.
We''ll try once more on 1 Nov. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/1982
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,'2026-10-29 14:20:33',499);
INSERT INTO "cases" VALUES('SP-1010','Ishaan S.','Premium',12,499,'ANALYSED',54,'EXPIRED_CARD','2026-10-27 09:06:00',0,0,'2026-11-03','11/11',1,NULL,0,0,NULL,'Hi Ishaan, thank you for learning with StudyPro for 12 months.
Your ₹499 Premium renewal on 27 Oct didn''t go through because your card has expired. It happens, and your access is safe until 3 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/1010
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3515','Sameer J.','Basic',2,199,'ANALYSED',51,'INSUFFICIENT_FUNDS','2026-10-26 11:41:00',0,0,'2026-11-02','1/1',1,NULL,0,0,NULL,'Hi Sameer, thank you for learning with StudyPro for 2 months.
Your ₹199 Basic renewal on 26 Oct didn''t go through because of a low balance. It happens, and your access is safe until 2 Nov.
We''ll try once more on 29 Oct. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/3515
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1330','Omkar H.','Basic',1,199,'ANALYSED',51,'INSUFFICIENT_FUNDS','2026-10-26 13:30:00',0,0,'2026-11-02','First billing cycle',1,NULL,0,0,NULL,'Hi Omkar, thank you for learning with StudyPro for 1 month.
Your ₹199 Basic renewal on 26 Oct didn''t go through because of a low balance. It happens, and your access is safe until 2 Nov.
We''ll try once more on 29 Oct. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/1330
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1453','Aarav H.','Basic',5,199,'ANALYSED',54,'EXPIRED_CARD','2026-10-27 11:58:00',0,0,'2026-11-03','4/4',1,NULL,0,0,NULL,'Hi Aarav, thank you for learning with StudyPro for 5 months.
Your ₹199 Basic renewal on 27 Oct didn''t go through because your card has expired. It happens, and your access is safe until 3 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/1453
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2176','Nisha B.','Basic',8,199,'ANALYSED',14,'INVALID_ACCOUNT','2026-10-27 13:39:00',0,0,'2026-11-03','7/7',1,NULL,0,0,NULL,'Hi Nisha, thank you for learning with StudyPro for 8 months.
Your ₹199 Basic renewal on 27 Oct didn''t go through because we couldn''t use the saved payment account. It happens, and your access is safe until 3 Nov.
Please add a new payment method, it takes about a minute: studypro.in/t/2176
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1401','Akash S.','Premium',11,499,'ACTION_TAKEN',51,'INSUFFICIENT_FUNDS','2026-10-26 13:33:00',1,0,'2026-11-02','10/10',1,NULL,0,0,NULL,'Hi Akash, thank you for learning with StudyPro for 11 months.
Your ₹499 Premium renewal on 26 Oct didn''t go through because of a low balance. It happens, and your access is safe until 2 Nov.
We''ll try once more on 1 Nov. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/1401
Reply STOP to stop all reminders.','template','2026-11-01 10:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2841','Shreya D.','Premium',19,499,'ACTION_TAKEN',51,'INSUFFICIENT_FUNDS','2026-10-28 11:29:00',1,0,'2026-11-04','18/18',1,NULL,0,0,NULL,'Hi Shreya, thank you for learning with StudyPro for 19 months.
Your ₹499 Premium renewal on 28 Oct didn''t go through because of a low balance. It happens, and your access is safe until 4 Nov.
We''ll try once more on 1 Nov. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/2841
Reply STOP to stop all reminders.','template','2026-11-01 10:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1047','Yash N.','Premium',13,499,'ACTION_TAKEN',51,'INSUFFICIENT_FUNDS','2026-10-28 09:35:00',1,0,'2026-11-04','12/12',1,NULL,0,0,NULL,'Hi Yash, thank you for learning with StudyPro for 13 months.
Your ₹499 Premium renewal on 28 Oct didn''t go through because of a low balance. It happens, and your access is safe until 4 Nov.
We''ll try once more on 1 Nov. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/1047
Reply STOP to stop all reminders.','template','2026-11-01 10:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3806','Tanvi J.','Basic',1,199,'ACTION_TAKEN',51,'INSUFFICIENT_FUNDS','2026-10-26 10:02:00',1,0,'2026-11-02','First billing cycle',1,NULL,0,0,NULL,'Hi Tanvi, thank you for learning with StudyPro for 1 month.
Your ₹199 Basic renewal on 26 Oct didn''t go through because of a low balance. It happens, and your access is safe until 2 Nov.
We''ll try once more on 29 Oct. If you''d rather pay now or pause reminders, it''s one tap: studypro.in/t/3806
Reply STOP to stop all reminders.','template','2026-10-29 10:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3008','Siddharth P.','Premium',23,499,'ACTION_TAKEN',54,'EXPIRED_CARD','2026-10-26 12:55:00',1,0,'2026-11-02','22/22',1,NULL,0,0,NULL,'Hi Siddharth, thank you for learning with StudyPro for 23 months.
Your ₹499 Premium renewal on 26 Oct didn''t go through because your card has expired. It happens, and your access is safe until 2 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/3008
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3782','Nikhil S.','Premium',26,499,'ACTION_TAKEN',54,'EXPIRED_CARD','2026-10-26 12:45:00',1,0,'2026-11-02','25/25',1,NULL,0,0,NULL,'Hi Nikhil, thank you for learning with StudyPro for 26 months.
Your ₹499 Premium renewal on 26 Oct didn''t go through because your card has expired. It happens, and your access is safe until 2 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/3782
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2287','Tara P.','Basic',1,199,'ACTION_TAKEN',54,'EXPIRED_CARD','2026-10-26 13:13:00',1,0,'2026-11-02','First billing cycle',1,NULL,0,0,NULL,'Hi Tara, thank you for learning with StudyPro for 1 month.
Your ₹199 Basic renewal on 26 Oct didn''t go through because your card has expired. It happens, and your access is safe until 2 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/2287
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-1861','Varun S.','Basic',9,199,'ACTION_TAKEN',54,'EXPIRED_CARD','2026-10-26 10:42:00',1,0,'2026-11-02','8/8',1,NULL,0,0,NULL,'Hi Varun, thank you for learning with StudyPro for 9 months.
Your ₹199 Basic renewal on 26 Oct didn''t go through because your card has expired. It happens, and your access is safe until 2 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/1861
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2627','Aisha T.','Basic',3,199,'ACTION_TAKEN',54,'EXPIRED_CARD','2026-10-27 11:27:00',1,0,'2026-11-03','2/2',1,NULL,0,0,NULL,'Hi Aisha, thank you for learning with StudyPro for 3 months.
Your ₹199 Basic renewal on 27 Oct didn''t go through because your card has expired. It happens, and your access is safe until 3 Nov.
You can add a new card or UPI in about a minute: studypro.in/t/2627
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2030','Gaurav M.','Premium',19,499,'ACTION_TAKEN',91,'BANK_TIMEOUT','2026-10-26 12:19:00',0,0,'2026-11-02','18/18',1,NULL,0,0,NULL,NULL,NULL,'2026-10-29 11:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2424','Swati H.','Basic',3,199,'ACTION_TAKEN',91,'BANK_TIMEOUT','2026-10-27 12:31:00',0,0,'2026-11-03','2/2',1,NULL,0,0,NULL,NULL,NULL,'2026-10-29 13:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2460','Neha G.','Basic',8,199,'ACTION_TAKEN',91,'BANK_TIMEOUT','2026-10-26 11:33:00',0,0,'2026-11-02','7/7',1,NULL,0,0,NULL,NULL,NULL,'2026-10-29 17:30:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-2541','Mitali K.','Basic',2,199,'ACTION_TAKEN',91,'BANK_TIMEOUT','2026-10-28 13:50:00',0,0,'2026-11-04','1/1',1,NULL,0,0,NULL,NULL,NULL,'2026-10-29 18:30:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3103','Pranav T.','Basic',2,199,'ACTION_TAKEN',91,'BANK_TIMEOUT','2026-10-26 10:00:00',0,0,'2026-11-02','1/1',1,NULL,0,0,NULL,NULL,NULL,'2026-10-29 19:00:00',NULL,NULL,NULL,NULL,0);
INSERT INTO "cases" VALUES('SP-3612','Pallavi V.','Basic',8,199,'ACTION_TAKEN',14,'INVALID_ACCOUNT','2026-10-28 11:26:00',1,0,'2026-11-04','7/7',1,NULL,0,0,NULL,'Hi Pallavi, thank you for learning with StudyPro for 8 months.
Your ₹199 Basic renewal on 28 Oct didn''t go through because we couldn''t use the saved payment account. It happens, and your access is safe until 4 Nov.
Please add a new payment method, it takes about a minute: studypro.in/t/3612
Reply STOP to stop all reminders.','template',NULL,NULL,NULL,NULL,NULL,0);
CREATE TABLE settings (k TEXT PRIMARY KEY, v TEXT);
INSERT INTO "settings" VALUES('clock','14:20');
CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit
BEGIN SELECT RAISE(ABORT, 'audit log is append-only'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit
BEGIN SELECT RAISE(ABORT, 'audit log is append-only'); END;
COMMIT;
