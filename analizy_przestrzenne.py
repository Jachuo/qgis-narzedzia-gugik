import os
from qgis.core import QgsProject, QgsMapLayer, Qgis, QgsMapLayerProxyModel, QgsCoordinateReferenceSystem, QgsVectorLayer, QgsRasterLayer
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QListWidgetItem, QFileDialog
import processing

class AnalizyPrzestrzenne:
    def __init__(self, iface, dlg, glowna_wtyczka):
        self.iface = iface
        self.dlg = dlg
        self.glowna_wtyczka = glowna_wtyczka
        
        self.konfiguruj_interfejs()

    def konfiguruj_interfejs(self):
        if hasattr(self.dlg, 'cmb_warstwa_zakresu'):
            self.dlg.cmb_warstwa_zakresu.setFilters(QgsMapLayerProxyModel.PolygonLayer)
            
        if hasattr(self.dlg, 'list_warstwy_do_ciecia'):
            self.odswiez_liste_warstw()
            
        if hasattr(self.dlg, 'btn_odswiez_liste'):
            self.dlg.btn_odswiez_liste.clicked.connect(self.odswiez_liste_warstw)
            
        if hasattr(self.dlg, 'btn_wykonaj_selekcje'):
            self.dlg.btn_wykonaj_selekcje.clicked.connect(self.wykonaj_selekcje)
            
        if hasattr(self.dlg, 'btn_przytnij_wszystko'):
            self.dlg.btn_przytnij_wszystko.clicked.connect(self.przytnij_wszystko)

        if hasattr(self.dlg, 'btn_folder_analiz'):
            self.dlg.btn_folder_analiz.clicked.connect(self.wybierz_folder_analiz)

    def wybierz_folder_analiz(self):
        folder = QFileDialog.getExistingDirectory(self.dlg, "Wybierz folder do zapisu analiz")
        if folder and hasattr(self.dlg, 'txt_folder_analiz'):
            self.dlg.txt_folder_analiz.setText(folder)

    def odswiez_liste_warstw(self):
        self.dlg.list_warstwy_do_ciecia.clear()
        if hasattr(self.dlg, 'list_rastry_do_ciecia'):
            self.dlg.list_rastry_do_ciecia.clear()
            
        warstwy = QgsProject.instance().mapLayers().values()
        
        for warstwa in warstwy:
            if warstwa.dataProvider() and warstwa.dataProvider().name() in ['wms', 'wmts']:
                continue

            item = QListWidgetItem(warstwa.name())
            item.setData(Qt.UserRole, warstwa.id()) 
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Unchecked) 
            
            if warstwa.type() == QgsMapLayer.VectorLayer:
                self.dlg.list_warstwy_do_ciecia.addItem(item)
            elif warstwa.type() == QgsMapLayer.RasterLayer:
                if hasattr(self.dlg, 'list_rastry_do_ciecia'):
                    self.dlg.list_rastry_do_ciecia.addItem(item)

    def _pobierz_zaznaczone_dane(self):
        warstwa_zakresu = self.dlg.cmb_warstwa_zakresu.currentLayer()
        if not warstwa_zakresu:
            self.iface.messageBar().pushMessage("Błąd", "Wybierz poligonową warstwę zakresu z listy!", level=Qgis.Warning, duration=4)
            return None, [], [], "", ""

        folder_wyjsciowy = ""
        if hasattr(self.dlg, 'txt_folder_analiz'):
            folder_wyjsciowy = self.dlg.txt_folder_analiz.text().strip()

        format_wektora = ".gpkg"
        if hasattr(self.dlg, 'rdbtn_shp') and self.dlg.rdbtn_shp.isChecked():
            format_wektora = ".shp"

        zaznaczone_wektory = []
        for i in range(self.dlg.list_warstwy_do_ciecia.count()):
            item = self.dlg.list_warstwy_do_ciecia.item(i)
            if item.checkState() == Qt.Checked:
                layer = QgsProject.instance().mapLayer(item.data(Qt.UserRole))
                if layer and layer.id() != warstwa_zakresu.id():
                    zaznaczone_wektory.append(layer)

        zaznaczone_rastry = []
        if hasattr(self.dlg, 'list_rastry_do_ciecia'):
            for i in range(self.dlg.list_rastry_do_ciecia.count()):
                item = self.dlg.list_rastry_do_ciecia.item(i)
                if item.checkState() == Qt.Checked:
                    layer = QgsProject.instance().mapLayer(item.data(Qt.UserRole))
                    if layer:
                        zaznaczone_rastry.append(layer)

        if not zaznaczone_wektory and not zaznaczone_rastry:
            self.iface.messageBar().pushMessage("Uwaga", "Zaznacz co najmniej jedną warstwę na liście!", level=Qgis.Warning, duration=4)
            return None, [], [], "", ""

        return warstwa_zakresu, zaznaczone_wektory, zaznaczone_rastry, folder_wyjsciowy, format_wektora


    def wykonaj_selekcje(self):
        warstwa_zakresu, zaznaczone_wektory, _, folder_wyjsciowy, format_wektora = self._pobierz_zaznaczone_dane()
        
        if not warstwa_zakresu: return
        if not zaznaczone_wektory:
            self.iface.messageBar().pushMessage("Uwaga", "Narzędzie selekcji działa tylko dla warstw wektorowych!", level=Qgis.Warning, duration=4)
            return

        self.iface.messageBar().pushMessage("Informacja", "Rozpoczęto selekcję przestrzenną...", level=Qgis.Info, duration=3)

        for warstwa in zaznaczone_wektory:
            sciezka_wyjscia = 'memory:'
            if folder_wyjsciowy:
                sciezka_wyjscia = os.path.join(folder_wyjsciowy, f"{warstwa.name()}_selekcja{format_wektora}")

            parametry = {
                'INPUT': warstwa,
                'PREDICATE': [0],
                'INTERSECT': warstwa_zakresu,
                'OUTPUT': sciezka_wyjscia
            }
            
            try:
                wynik = processing.run("native:extractbylocation", parametry)
                ww = wynik['OUTPUT']
                if isinstance(ww, str):
                    ww = QgsVectorLayer(ww, f"{warstwa.name()} (selekcja)", "ogr")
                else:
                    ww.setName(f"{warstwa.name()} (selekcja)")
                
                if ww.isValid():
                    QgsProject.instance().addMapLayer(ww)
            except Exception as e:
                self.iface.messageBar().pushMessage("Błąd", f"Nie udało się wyekstrahować: {warstwa.name()}", level=Qgis.Critical, duration=4)

        self.iface.messageBar().pushMessage("Sukces", "Selekcja zakończona!", level=Qgis.Success, duration=4)
        if hasattr(self.glowna_wtyczka, 'wymus_kolejnosc_warstw'): self.glowna_wtyczka.wymus_kolejnosc_warstw()


    def przytnij_wszystko(self):
        warstwa_zakresu, zaznaczone_wektory, zaznaczone_rastry, folder_wyjsciowy, format_wektora = self._pobierz_zaznaczone_dane()
        
        if not warstwa_zakresu or (not zaznaczone_wektory and not zaznaczone_rastry): return

        self.iface.messageBar().pushMessage("Informacja", "Rozpoczęto przycinanie warstw...", level=Qgis.Info, duration=3)

        # wektory
        for warstwa in zaznaczone_wektory:
            sciezka_wyjscia = 'memory:'
            if folder_wyjsciowy:
                sciezka_wyjscia = os.path.join(folder_wyjsciowy, f"{warstwa.name()}_przyciete{format_wektora}")

            parametry_wektor = {
                'INPUT': warstwa,
                'OVERLAY': warstwa_zakresu,
                'OUTPUT': sciezka_wyjscia
            }
            try:
                wynik = processing.run("native:clip", parametry_wektor)
                ww = wynik['OUTPUT']
                if isinstance(ww, str):
                    ww = QgsVectorLayer(ww, f"{warstwa.name()} (przycięte)", "ogr")
                else:
                    ww.setName(f"{warstwa.name()} (przycięte)")
                if ww.isValid(): QgsProject.instance().addMapLayer(ww)
            except Exception as e:
                self.iface.messageBar().pushMessage("Błąd", f"Nie udało się przyciąć wektora: {warstwa.name()}", level=Qgis.Critical, duration=4)

        # rastry
        for warstwa in zaznaczone_rastry:
            sciezka_wyjscia = 'TEMPORARY_OUTPUT'
            if folder_wyjsciowy:
                sciezka_wyjscia = os.path.join(folder_wyjsciowy, f"{warstwa.name()}_przyciete.tif")

            parametry_raster = {
                'INPUT': warstwa,
                'MASK': warstwa_zakresu,
                'SOURCE_CRS': QgsCoordinateReferenceSystem('EPSG:2180'),
                'TARGET_CRS': QgsCoordinateReferenceSystem('EPSG:2180'),
                'CROP_TO_CROP_BBOX': True,
                'KEEP_RESOLUTION': True,
                'ALPHA_BAND': True,
                'NODATA': -9999.0,
                'OUTPUT': sciezka_wyjscia
            }
            try:
                wynik = processing.run("gdal:cliprasterbymasklayer", parametry_raster)
                wr = QgsRasterLayer(wynik['OUTPUT'], f"{warstwa.name()} (przycięte)")
                if wr.isValid(): QgsProject.instance().addMapLayer(wr)
            except Exception as e:
                self.iface.messageBar().pushMessage("Błąd", f"Nie udało się przyciąć rastra: {warstwa.name()}", level=Qgis.Critical, duration=4)

        self.iface.messageBar().pushMessage("Sukces", "Przycinanie zakończone!", level=Qgis.Success, duration=4)
        if hasattr(self.glowna_wtyczka, 'wymus_kolejnosc_warstw'): self.glowna_wtyczka.wymus_kolejnosc_warstw()