"""Check original workbook cells with an independent standard-library XML reader."""
from pathlib import Path
import json,zipfile,xml.etree.ElementTree as ET,hashlib
R=Path(__file__).resolve().parent
N={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def check():
 receipt=json.loads((R/'DATA_INTAKE.json').read_text());source=R/'sources/ENB2012_data.xlsx';assert hashlib.sha256(source.read_bytes()).hexdigest()==receipt['raw_xlsx_sha256'];data=json.loads((R/'data.json').read_text());assert hashlib.sha256((R/'data.json').read_bytes()).hexdigest()==receipt['parsed_data_sha256']
 with zipfile.ZipFile(source) as archive:
  root=ET.fromstring(archive.read('xl/worksheets/sheet1.xml'));numeric={}
  for row in root.findall('.//s:sheetData/s:row',N):
   index=int(row.attrib['r'])
   if index==1:continue
   cells={}
   for cell in row.findall('s:c',N):
    address=cell.attrib['r'];column=''.join(c for c in address if c.isalpha());value=cell.find('s:v',N)
    if column not in list('ABCDEFGHIJ') or value is None:continue
    assert cell.attrib.get('t') not in ['s','b','str'],address
    cells[column]=float(value.text)
   if cells:
    assert set(cells)==set('ABCDEFGHIJ'),index;numeric[index]=[cells[c] for c in 'ABCDEFGHIJ']
 assert len(numeric)==len(data['rows'])==768
 for row in data['rows']:assert row['x']+[row['heating_load'],row['cooling_load']]==numeric[row['source_excel_row']]
 return {'passed':True,'numeric_rows_checked':768,'numeric_cells_checked':7680,'method':'Independent zip/XML reader; openpyxl not imported','model_or_calibration_outcomes_used':False}

if __name__=='__main__':
 result=check();p=R/'qa/data-intake-check.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
