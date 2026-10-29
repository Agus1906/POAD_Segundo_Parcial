def limpiar_calle(calle):
    c = str(calle).upper().strip()
    reemplazos = {
        "ESPAA": "AV. ESPAÑA",
        "ESPAÑA": "AV. ESPAÑA",
        "COLON": "AV. COLÓN",
        "AV COLON": "AV. COLÓN",
        "AV. COLON": "AV. COLÓN",
        "SAN MARTIN": "AV. SAN MARTÍN",
        "AV SAN MARTIN": "AV. SAN MARTÍN",
        "AV. SAN MARTIN": "AV. SAN MARTÍN",
        "9 DE JULIO": "AV. 9 DE JULIO",
        "AV 9 DE JULIO": "AV. 9 DE JULIO",
        "AV. 9 DE JULIO": "AV. 9 DE JULIO",
        "LAS HERAS": "AV. LAS HERAS",
        "AV LAS HERAS": "AV. LAS HERAS",
        "AV. LAS HERAS": "AV. LAS HERAS",
        "ARISTIDES VILLANUEVA": "AV. ARÍSTIDES VILLANUEVA",
        "ARISTIDES": "AV. ARÍSTIDES VILLANUEVA",
        "AV B MITRE": "AV. BARTOLOMÉ MITRE",
        "B MITRE": "AV. BARTOLOMÉ MITRE",
        "AV. BARTOLOME MITRE": "AV. BARTOLOMÉ MITRE",
        "SAN JUAN": "CALLE SAN JUAN",
        "RIOJA": "CALLE LA RIOJA",
        "LA RIOJA": "CALLE LA RIOJA",
        "PATRICIAS MENDOCINAS": "CALLE PATRICIAS MENDOCINAS"
    }
    return reemplazos.get(c, c)


