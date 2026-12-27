import os,sys
import pandas as pd
import time

# cấu hình đường dẫn (trực tiếp từ thư mục gốc của dự án)
CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(CURRENT, "..", ".."))
for p in (ROOT, CURRENT):
    if p not in sys.path:
        sys.path.insert(0, p)
print(f"ROOT: {ROOT}")
from upload_exc import add_sheet, generate_sheet, read_sheet, update_data
DATA = os.path.join(ROOT, "data")
EXCERCISES = os.path.join(DATA, "exercises.xlsx")
print(f"EXCERCISES: {EXCERCISES}")


# kiểm tra sự tồn tại của nhánh dữ liệu chỉ định
def check_status_sheet(sheet_name: str):
    try:
        if os.path.exists(sheet_name):
            df = pd.read_excel(sheet_name)
            if 'result' in df.columns:
                return True
            else:
                return False
    except OSError as os_error:
        print(f"OS error: {os_error}")
        return False
    except Exception as error:
        print(f"Error: {error}")
        return False

# xử lí dữ liệu từ file excel
def string_spliting(data: str):
    try:
        symbols = ["\n", "\r", "\t", "\f", "\v"]
        results = []
        for obj in data.split("\n"):
            if obj.strip():
                
                if any(symbol in obj for symbol in symbols):
                    for symbol in symbols:
                        obj = obj.replace(symbol, "\n")
                        
                    for sub_obj in obj.split("\n"):
                        if sub_obj.strip():
                            results.append(sub_obj.strip())
                results.append(obj.strip())
        return results
    except Exception as e:
        print(f"Error in string_spliting: {e}")
        return []

# lấy dữ liệu từ file excel
def read_results(sheet_name: str):
    """Đọc dữ liệu từ một file Excel trong data/."""
    try:
        target_path = sheet_name
        if not os.path.isabs(target_path) and not os.path.exists(target_path):
            target_path = os.path.join(DATA, target_path)
        df = pd.read_excel(target_path)
        results = df['result']
        return results
    except FileNotFoundError as e:
        print(f"File not found: {e}")
        return pd.DataFrame()  # Return an empty DataFrame if the file doesn't exist
    except Exception as e:
        print(f"Error reading results: {e}")
        return pd.DataFrame()  # Return an empty DataFrame on any other error
    

if __name__ == "__main__":
    # Example usage
    
    test_string = "Line 1\nLine 2\n\nLine 3"
    split_result = string_spliting(test_string)
    # print(split_result) 
    time.sleep(1)  # Optional: Sleep for a second to simulate processing time
    
    results_display = read_results(EXCERCISES)
    # print(results_display)
    time.sleep(1)  # Optional: Sleep for a second to simulate processing time
    
    for sheet in results_display:
        # print(f"Processing sheet: {sheet}")
        queue_results = [x for x in results_display]
        for record in range(len(queue_results)):
            processed_results = string_spliting(queue_results[record])
            print(f"Processed results for record {record}: {processed_results}")
            updated_sheet_name = update_data(
                
                EXCERCISES, 
                record, 
                processed_results
            )
            print(f"Updated sheet name: {updated_sheet_name}")
            
            
            
        # print(queue_results)
            
        # processed_rs = string_spliting(queue_results[0])
        # update_sheet = update_data(EXCERCISES, 1, processed_rs)

        # print(f"Updated sheet name: {update_sheet}")
            
        
       