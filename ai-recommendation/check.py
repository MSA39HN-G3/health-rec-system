import requests


file = open('check.txt', 'r', encoding='utf-8')
for line in file:
    url = "http://192.168.169.196:8080/ppr501.22/recommend"
    headers = {
        "x-api-key": "nhom3deptrai",
        "Accept": "application/json"
    }
    # Define the payload data you want to send
    payload = {
        "trieu_chung": line.strip()
    }
    # Send the POST request with JSON data
    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 200:  # 201 means "Created"
        json = response.json()
        try:
            #print("Data created successfully!")
            print(json[0]['Chuyen_Khoa'])
        except:
            #print("Data created unsuccessfully!")
            print('N/a')
    else:
        print(f"Error: {response.status_code}")
