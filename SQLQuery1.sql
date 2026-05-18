CREATE DATABASE MarcketPlace

USE MarcketPlace

CREATE TABLE usuarios(
    id INT PRIMARY KEY,
    nombre VARCHAR(100),
    correo VARCHAR(100),
    password VARCHAR(100),
    rol VARCHAR(50)
);

CREATE TABLE publicaciones(
    id INT PRIMARY KEY,
    restaurante VARCHAR(100),
    residuo VARCHAR(100),
    cantidad VARCHAR(50),
    ubicacion VARCHAR(100),
    precio VARCHAR(50)
);

ALTER TABLE usuarios DROP COLUMN id;
ALTER TABLE usuarios ADD id INT IDENTITY(1,1) PRIMARY KEY;

DROP TABLE usuarios;

CREATE TABLE usuarios (
    id INT IDENTITY(1,1) PRIMARY KEY,
    nombre VARCHAR(100),
    correo VARCHAR(100),
    password VARCHAR(100),
    rol VARCHAR(50)
);

DROP TABLE publicaciones;

CREATE TABLE publicaciones (
    id INT IDENTITY(1,1) PRIMARY KEY,
    restaurante VARCHAR(100),
    residuo VARCHAR(100),
    cantidad VARCHAR(50),
    ubicacion VARCHAR(100),
    precio VARCHAR(50)
);

SELECT * FROM usuarios

SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMNPROPERTY(OBJECT_ID('usuarios'), COLUMN_NAME, 'IsIdentity') AS es_identity
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'usuarios';

SELECT * FROM publicaciones

sp_help usuarios