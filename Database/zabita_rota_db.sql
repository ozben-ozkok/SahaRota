-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Anamakine: 127.0.0.1:3306
-- Üretim Zamanı: 16 Ara 2026, 05:01:36
-- Sunucu sürümü: 9.7.4
-- PHP Sürümü: 8.5.13

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Veritabanı: `zabita_rota_db`
--

-- --------------------------------------------------------

--
-- Tablo için tablo yapısı `kategoriler`
--

DROP TABLE IF EXISTS `kategoriler`;
CREATE TABLE IF NOT EXISTS `kategoriler` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `ad` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `tekrar_pencere_gun` int NOT NULL DEFAULT '30',
  `tekrar_yaricap_metre` double NOT NULL DEFAULT '50',
  `oncelik_katsayisi` int NOT NULL DEFAULT '1',
  `aktif_mi` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_kategoriler_ad` (`ad`)
) ;

--
-- Tablo döküm verisi `kategoriler`
--

INSERT INTO `kategoriler` (`id`, `ad`, `tekrar_pencere_gun`, `tekrar_yaricap_metre`, `oncelik_katsayisi`, `aktif_mi`) VALUES
(1, 'Kaldirim Isgali', 30, 50, 3, 1),
(2, 'Gurultu Sikayeti', 15, 75, 2, 1),
(3, 'Cevre ve Atik', 20, 60, 2, 1),
(4, 'Seyyar Satici', 10, 100, 2, 1);

-- --------------------------------------------------------

--
-- Tablo için tablo yapısı `kullanicilar`
--

DROP TABLE IF EXISTS `kullanicilar`;
CREATE TABLE IF NOT EXISTS `kullanicilar` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `ad_soyad` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `sicil_no` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `rol` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'memur',
  `aktif_mi` tinyint(1) NOT NULL DEFAULT '1',
  `olusturulma_tarihi` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_kullanicilar_sicil_no` (`sicil_no`)
) ;

--
-- Tablo döküm verisi `kullanicilar`
--

INSERT INTO `kullanicilar` (`id`, `ad_soyad`, `sicil_no`, `rol`, `aktif_mi`, `olusturulma_tarihi`) VALUES
(1, 'Mehmet Kaya', 'ZB-101', 'memur', 1, '2026-12-16 04:40:25.898597'),
(2, 'Ayse Demir', 'ZB-102', 'memur', 1, '2026-12-16 04:40:25.898597'),
(3, 'Hakan Yilmaz', 'ZB-201', 'amir', 1, '2026-12-16 04:40:25.898597'),
(4, 'Zeynep Arslan', 'OP-301', 'operator', 1, '2026-12-16 04:40:25.898597');

-- --------------------------------------------------------

--
-- Tablo için tablo yapısı `rotalar`
--

DROP TABLE IF EXISTS `rotalar`;
CREATE TABLE IF NOT EXISTS `rotalar` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `baslik` varchar(140) COLLATE utf8mb4_unicode_ci NOT NULL,
  `atanan_kullanici_id` bigint UNSIGNED DEFAULT NULL,
  `olusturan_kullanici_id` bigint UNSIGNED DEFAULT NULL,
  `vardiya_tarihi` date NOT NULL,
  `durum` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'planlandi',
  `olusturulma_tarihi` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `fk_rotalar_olusturan` (`olusturan_kullanici_id`),
  KEY `idx_rotalar_atanan_vardiya` (`atanan_kullanici_id`,`vardiya_tarihi` DESC)
) ;

--
-- Tablo döküm verisi `rotalar`
--

INSERT INTO `rotalar` (`id`, `baslik`, `atanan_kullanici_id`, `olusturan_kullanici_id`, `vardiya_tarihi`, `durum`, `olusturulma_tarihi`) VALUES
(1, 'Buca Merkez Isgal ve Denetim Rotasi', 1, 3, '2026-12-16', 'planlandi', '2026-12-16 04:40:26.039546'),
(2, 'Sirinyer - Firat Aksam Denetim Rotasi', 2, 3, '2026-12-16', 'devam_ediyor', '2026-12-16 04:40:26.039546');

-- --------------------------------------------------------

--
-- Tablo için tablo yapısı `rota_duraklari`
--

DROP TABLE IF EXISTS `rota_duraklari`;
CREATE TABLE IF NOT EXISTS `rota_duraklari` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `rota_id` bigint UNSIGNED NOT NULL,
  `sikayet_id` bigint UNSIGNED NOT NULL,
  `durak_sirasi` int NOT NULL,
  `tahmini_varis` datetime(6) DEFAULT NULL,
  `ziyaret_tarihi` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_rota_durak_sirasi` (`rota_id`,`durak_sirasi`),
  UNIQUE KEY `uq_rota_sikayet` (`rota_id`,`sikayet_id`),
  KEY `idx_rota_duraklari_sikayet` (`sikayet_id`)
) ;

--
-- Tablo döküm verisi `rota_duraklari`
--

INSERT INTO `rota_duraklari` (`id`, `rota_id`, `sikayet_id`, `durak_sirasi`, `tahmini_varis`, `ziyaret_tarihi`) VALUES
(1, 1, 1, 1, '2026-12-16 09:30:00.000000', NULL),
(2, 1, 2, 2, '2026-12-16 09:50:00.000000', NULL),
(3, 2, 3, 1, '2026-12-16 18:15:00.000000', '2026-12-16 18:20:00.000000'),
(4, 2, 5, 2, '2026-12-16 19:00:00.000000', NULL);

-- --------------------------------------------------------

--
-- Tablo için tablo yapısı `sikayetler`
--

DROP TABLE IF EXISTS `sikayetler`;
CREATE TABLE IF NOT EXISTS `sikayetler` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `kategori_id` bigint UNSIGNED NOT NULL,
  `ilce` varchar(80) COLLATE utf8mb4_unicode_ci NOT NULL,
  `mahalle` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `adres_metni` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `enlem` double DEFAULT NULL,
  `boylam` double DEFAULT NULL,
  `durum` varchar(25) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'beklemede',
  `tekrar_mi` tinyint(1) NOT NULL DEFAULT '0',
  `tekrar_edilen_sikayet_id` bigint UNSIGNED DEFAULT NULL,
  `tekrar_sayisi` int NOT NULL DEFAULT '0',
  `olusturulma_tarihi` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `cozulme_tarihi` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_sikayetler_kategori_tarih` (`kategori_id`,`olusturulma_tarihi` DESC),
  KEY `idx_sikayetler_mahalle_tarih` (`mahalle`,`olusturulma_tarihi` DESC),
  KEY `idx_sikayetler_durum_tarih` (`durum`,`olusturulma_tarihi` DESC),
  KEY `idx_sikayetler_tekrar_edilen` (`tekrar_edilen_sikayet_id`),
  KEY `idx_sikayetler_koordinat` (`enlem`,`boylam`)
) ;

--
-- Tablo döküm verisi `sikayetler`
--

INSERT INTO `sikayetler` (`id`, `kategori_id`, `ilce`, `mahalle`, `adres_metni`, `enlem`, `boylam`, `durum`, `tekrar_mi`, `tekrar_edilen_sikayet_id`, `tekrar_sayisi`, `olusturulma_tarihi`, `cozulme_tarihi`) VALUES
(1, 1, 'Buca', 'Ataturk', 'Ataturk Cad. No: 42 Onu Masa/Sandalye Isgali', 38.38214, 27.17452, 'rotada', 0, NULL, 1, '2026-12-05 10:15:00.000000', NULL),
(2, 1, 'Buca', 'Ataturk', 'Ataturk Cad. No: 44 Onu Kaldirim Isgali Devam Ediyor', 38.382165, 27.17455, 'beklemede', 1, 1, 0, '2026-12-11 14:20:00.000000', NULL),
(3, 2, 'Buca', 'Sirinyer', 'Menderes Cad. No: 18 Isletme Hoparlor Gurultusu', 38.3912, 27.1528, 'inceleniyor', 0, NULL, 0, '2026-12-12 21:45:00.000000', NULL),
(4, 3, 'Buca', 'Yildiz', '214. Sokak No: 9 Moloz ve Cuval Atigi', 38.37541, 27.1689, 'cozuldu', 0, NULL, 0, '2026-12-02 09:00:00.000000', '2026-12-03 16:30:00.000000'),
(5, 4, 'Buca', 'Firat', 'Firat Cad. Pazar Girisi Izinsiz Tezgah', 38.36895, 27.18123, 'beklemede', 0, NULL, 0, '2026-12-14 08:40:00.000000', NULL);

-- --------------------------------------------------------

--
-- Tablo için tablo yapısı `sikayet_loglari`
--

DROP TABLE IF EXISTS `sikayet_loglari`;
CREATE TABLE IF NOT EXISTS `sikayet_loglari` (
  `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT,
  `sikayet_id` bigint UNSIGNED NOT NULL,
  `degistiren_id` bigint UNSIGNED DEFAULT NULL,
  `eski_durum` varchar(25) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `yeni_durum` varchar(25) COLLATE utf8mb4_unicode_ci NOT NULL,
  `not_metni` text COLLATE utf8mb4_unicode_ci,
  `olusturulma_tarihi` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `fk_sikayet_loglari_kullanici` (`degistiren_id`),
  KEY `idx_sikayet_loglari_sikayet_tarih` (`sikayet_id`,`olusturulma_tarihi` DESC)
) ;

--
-- Tablo döküm verisi `sikayet_loglari`
--

INSERT INTO `sikayet_loglari` (`id`, `sikayet_id`, `degistiren_id`, `eski_durum`, `yeni_durum`, `not_metni`, `olusturulma_tarihi`) VALUES
(1, 1, 4, NULL, 'beklemede', 'Vatandas tarafindan kaldirim isgali kaydi acildi.', '2026-12-16 04:49:06.858427'),
(2, 1, 3, 'beklemede', 'rotada', 'Buca Merkez Isgal ve Denetim Rotasina eklendi.', '2026-12-16 04:49:06.858427'),
(3, 2, 4, NULL, 'beklemede', 'Ayni noktada tekrar sikayet olarak kaydedildi.', '2026-12-16 04:49:06.858427'),
(4, 3, 2, 'beklemede', 'inceleniyor', 'Aksam vardiyasinda ekip yerinde incelemeye basladi.', '2026-12-16 04:49:06.858427'),
(5, 4, 1, 'inceleniyor', 'cozuldu', 'Moloz ve cuval atiklari kaldirildi, alan temizlendi.', '2026-12-16 04:49:06.858427');

--
-- Dökümü yapılmış tablolar için kısıtlamalar
--

--
-- Tablo kısıtlamaları `rotalar`
--
ALTER TABLE `rotalar`
  ADD CONSTRAINT `fk_rotalar_atanan` FOREIGN KEY (`atanan_kullanici_id`) REFERENCES `kullanicilar` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_rotalar_olusturan` FOREIGN KEY (`olusturan_kullanici_id`) REFERENCES `kullanicilar` (`id`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Tablo kısıtlamaları `rota_duraklari`
--
ALTER TABLE `rota_duraklari`
  ADD CONSTRAINT `fk_rota_duraklari_rota` FOREIGN KEY (`rota_id`) REFERENCES `rotalar` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_rota_duraklari_sikayet` FOREIGN KEY (`sikayet_id`) REFERENCES `sikayetler` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE;

--
-- Tablo kısıtlamaları `sikayetler`
--
ALTER TABLE `sikayetler`
  ADD CONSTRAINT `fk_sikayetler_kategori` FOREIGN KEY (`kategori_id`) REFERENCES `kategoriler` (`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_sikayetler_tekrar_edilen` FOREIGN KEY (`tekrar_edilen_sikayet_id`) REFERENCES `sikayetler` (`id`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Tablo kısıtlamaları `sikayet_loglari`
--
ALTER TABLE `sikayet_loglari`
  ADD CONSTRAINT `fk_sikayet_loglari_kullanici` FOREIGN KEY (`degistiren_id`) REFERENCES `kullanicilar` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_sikayet_loglari_sikayet` FOREIGN KEY (`sikayet_id`) REFERENCES `sikayetler` (`id`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
