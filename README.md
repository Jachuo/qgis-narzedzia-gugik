# Narzędzia GIS GUGiK

**Narzędzia GIS GUGiK** to autorska wtyczka do oprogramowania QGIS, zaprojektowana w celu maksymalnego uproszczenia i automatyzacji procesu pozyskiwania oraz przetwarzania danych przestrzennych z oficjalnych państwowych rejestrów (usługi GUGiK, POLSA). 

Wtyczka łączy w sobie moduł pobierania danych (WCS, WFS, WMS) z modułem analiz przestrzennych, pozwalając na płynną pracę na bez konieczności opuszczania środowiska QGIS.

## Główne funkcjonalności

### 1. Moduł Pobierania Danych
* **Dane Rastrowe (WCS):** Pobieranie Numerycznego Modelu Terenu (NMT) i Pokrycia Terenu (NMPT) w formatach GeoTIFF oraz ASCII (z obsługą układów KRON86 i EVRF2007), oraz map pokrycia terenu NSIS (POLSA).
* **Dane Wektorowe (WFS):** Automatyczne pobieranie wektorowych granic administracyjnych z Państwowego Rejestru Granic (PRG) oraz bazy adresowej EMUiA (osobne warstwy dla punktów adresowych i ulic).
* **Podkłady Mapowe (WMS/WMTS):** Zautomatyzowane dodawanie kafelków OpenStreetMap, BDOT10k oraz wczytywanie Krajowej Integracji Ewidencji Gruntów (KIEG) z zachowaniem odpowiedniej hierarchii w drzewie warstw QGIS.
* **Ortofotomapy Archiwalne:** Możliwość ładowania i porównywania historycznych ortofotomap z wybranych lat.
* **Inteligentny Zasięg:** Definiowanie obszaru pobierania poprzez ręczne rysowanie Bounding Boxa (BBOX) na mapie lub automatyczne zaczytywanie Extentu z dowolnej warstwy wektorowej w projekcie.

### 2. Moduł Analiz Przestrzennych
* **Selekcja Wektorów:** Wykorzystanie algorytmu przestrzennego (Extract by Location) do izolowania i eksportu obiektów wektorowych (np. budynków, działek), które wpadają w poligonową maskę zakresu (bez niszczenia ich oryginalnej geometrii).
* **Przycinanie Rastrów (GDAL):** Zaawansowane kadrowanie pobranych modeli NMT/NMPT do nieregularnych masek wektorowych z automatycznym generowaniem kanału przezroczystości (Alpha Band) i mapowaniem wartości `NoData` (-9999) w celu eliminacji "czarnych ramek".

## Wymagania systemowe
* **QGIS:** Wersja 3.x (testowane na API PyQGIS 3).
* Aktywne połączenie z internetem (wymagane do komunikacji z API Geoportalu).
* Zalecany układ współrzędnych projektu: **PUWG 1992 (EPSG:2180)**.
