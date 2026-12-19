"""Test için sentetik Quad-X STEP montajı üretir (dronev'in kendi çizimi, MIT).

Parçalar adlarıyla XCAF montajına yazılır: iki karbon plaka, dört içi boş karbon kol borusu, dört motor.
Analitik kütle özellikleri bilindiği için STEP hattının doğrulanmasında referans olarak kullanılır.
Gereksinim (yalnız bu betik): cadquery-ocp. Kullanım: python araclar/step_ornek_uret.py tests/veri/quad_step_ornek.step
"""

import math
import sys

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool

MM = 1.0  # STEP birimi mm
PLAKA = (140.0, 140.0, 2.0)      # mm
PLAKA_ARALIK = 30.0              # plaka orta düzlemleri arası
BORU_DIS, BORU_IC, BORU_BOY = 16.0, 14.0, 230.0
KOL_BAS = 40.0                   # borunun merkeze en yakın ucu
MOTOR_R, MOTOR_H = 14.0, 20.0


def _tasi(shape, x=0.0, y=0.0, z=0.0):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(x, y, z))
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def parcalar():
    p = []
    for ad, z in (("top_plate_carbon", PLAKA_ARALIK / 2), ("bottom_plate_carbon", -PLAKA_ARALIK / 2)):
        kutu = BRepPrimAPI_MakeBox(gp_Pnt(-PLAKA[0] / 2, -PLAKA[1] / 2, z - PLAKA[2] / 2), *PLAKA).Shape()
        p.append((ad, kutu))
    for i, aci in enumerate((45, 135, 225, 315)):
        a = math.radians(aci)
        d = gp_Dir(math.cos(a), math.sin(a), 0)
        bas = gp_Pnt(KOL_BAS * math.cos(a), KOL_BAS * math.sin(a), 0)
        dis = BRepPrimAPI_MakeCylinder(gp_Ax2(bas, d), BORU_DIS / 2, BORU_BOY).Shape()
        ic = BRepPrimAPI_MakeCylinder(gp_Ax2(bas, d), BORU_IC / 2, BORU_BOY).Shape()
        p.append((f"arm_tube_carbon_{i + 1}", BRepAlgoAPI_Cut(dis, ic).Shape()))
        uc = KOL_BAS + BORU_BOY - MOTOR_R
        m = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(uc * math.cos(a), uc * math.sin(a), BORU_DIS / 2),
                                            gp_Dir(0, 0, 1)), MOTOR_R, MOTOR_H).Shape()
        p.append((f"motor_{i + 1}", m))
    return p


def yaz(yol: str):
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    for ad, sh in parcalar():
        lab = st.AddShape(sh, False)
        TDataStd_Name.Set_s(lab, TCollection_ExtendedString(ad))
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    w = STEPCAFControl_Writer()
    w.SetNameMode(True)
    w.Transfer(doc, STEPControl_AsIs)
    assert w.Write(yol) == IFSelect_RetDone


if __name__ == "__main__":
    yaz(sys.argv[1])
