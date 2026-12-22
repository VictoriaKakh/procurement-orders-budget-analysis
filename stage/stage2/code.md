```python
# 2 этап. Переходим к чистке по order_id. Было 25 дубликатов
df=df.drop_duplicates(subset='order_id', keep='last')
print(f'Изначально было {len(df_raw)} строк, дублей было {duple_count}, из них дублей по order_id {duple_count_order_id}. После удаления осталось {len(df)} строк.')

# #Переходим к чистке по quantity<0
print(df.loc[mask_min,'quantity'])
df = df.drop(index=[155,304,318,413,900,912,1172,1183])
print(f'Количяество строк после удаления дубликатов и  отрицательных quantity {len(df)}')

#работааем с регистром supplier, status, comment
print(f'Количество уникальных значений "supplier" ДО преобразований: {len(df['supplier'].value_counts().reset_index()['supplier'].tolist())}')
df['supplier']=df['supplier'].str.strip().str.lower()
#print(df['supplier'].value_counts()) #возвращает распределние частот
print(f'Количество уникальных значений "supplier" после преобразований: {len(df['supplier'].value_counts().reset_index()['supplier'].tolist())}')
print(f'Количество уникальных значений "status" ДО преобразований: {len(df['status'].value_counts().reset_index()['status'].tolist())}')
df['status']=df['status'].str.strip().str.lower()
print(f'Количество уникальных значений "status" после преобразований: {len(df['status'].value_counts().reset_index()['status'].tolist())}')

df['comment']=df['comment'].str.strip().str.lower()

df['warehouses']=df['warehouses'].str.strip().str.lower()

#приводим к нужному типу данных
mask_date1=df['order_date'].str.contains(r'\d{2}\.\d{2}\.\d{4}', regex=True)
mask_date2=df['order_date'].str.contains(r'\d{2}/\d{2}/\d{4}', regex=True)
mask_date3=df['order_date'].str.contains(r'\d{4}-\d{2}-\d{2}', regex=True)
df['order_date_new'] = pd.Series(index=df.index, dtype='str')
df['order_date_new']=pd.to_datetime(df['order_date_new'])
df.loc[mask_date1,'order_date_new']=pd.to_datetime(df['order_date'], format='%d.%m.%Y', dayfirst=True, errors='coerce')
df.loc[mask_date2,'order_date_new']=pd.to_datetime(df['order_date'], format='%d/%m/%Y', dayfirst=True, errors='coerce')
df.loc[mask_date3,'order_date_new']=pd.to_datetime(df['order_date'], format='%Y-%m-%d', errors='coerce')

mask_planned_date1=df['planned_date'].str.contains(r'\d{2}\.\d{2}\.\d{4}', regex=True)
mask_planned_date2=df['planned_date'].str.contains(r'\d{2}/\d{2}/\d{4}', regex=True)
mask_planned_date3=df['planned_date'].str.contains(r'\d{4}-\d{2}-\d{2}', regex=True)
df['planned_date_new'] = pd.Series(index=df.index, dtype='str')
df['planned_date_new']=pd.to_datetime(df['planned_date_new'])
df.loc[mask_planned_date1,'planned_date_new']=pd.to_datetime(df['planned_date'], format='%d.%m.%Y', dayfirst=True, errors='coerce')
df.loc[mask_planned_date2,'planned_date_new']=pd.to_datetime(df['planned_date'], format='%d/%m/%Y', dayfirst=True, errors='coerce')
df.loc[mask_planned_date3,'planned_date_new']=pd.to_datetime(df['planned_date'], format='%Y-%m-%d', errors='coerce')

mask_actual_date1=df['actual_date'].str.contains(r'\d{2}\.\d{2}\.\d{4}', regex=True)
mask_actual_date2=df['actual_date'].str.contains(r'\d{2}/\d{2}/\d{4}', regex=True)
mask_actual_date3=df['actual_date'].str.contains(r'\d{4}-\d{2}-\d{2}', regex=True)
df['actual_date_new'] = pd.Series(index=df.index, dtype='str')
df['actual_date_new']=pd.to_datetime(df['actual_date_new'])
df.loc[mask_actual_date1,'actual_date_new']=pd.to_datetime(df['actual_date'], format='%d.%m.%Y', dayfirst=True, errors='coerce')
df.loc[mask_actual_date2,'actual_date_new']=pd.to_datetime(df['actual_date'], format='%d/%m/%Y', dayfirst=True, errors='coerce')
df.loc[mask_actual_date3,'actual_date_new']=pd.to_datetime(df['actual_date'], format='%Y-%m-%d', errors='coerce')

df['order_date']=df['order_date_new']
df['planned_date']=df['planned_date_new']
df['actual_date']=df['actual_date_new']



#проверка пропусков
print(f'Количество пропусков в order_date в исходной таблицу: {df_raw['order_date'].isna().sum()} и после преобразования с учетом удаления дубликатов по order_id: {df['order_date'].isna().sum()}')
print(f'Количество пропусков в actual_date в исходной таблицу: {df_raw['actual_date'].isna().sum()} и после преобразования с учетом удаления дубликатов по order_id и отрицательных quantity: {df['actual_date'].isna().sum()}')
print(f'Количество пропусков в planned_date в исходной таблицу: {df_raw['planned_date'].isna().sum()} и после преобразования с учетом удаления дубликатов по order_id и отрицательных quantity: {df['planned_date'].isna().sum()}')
df['unit_price']=df['unit_price'].str.replace(' ','',regex=False)
df['unit_price']=df['unit_price'].str.replace(',','.',regex=False)
#проверим что в unit_price не осталось значений, которые невозможно преобразовать в числовой тип или их осталось 37, как изначально пропусков в таблице
df['unit_price']=pd.to_numeric(df['unit_price'], errors='coerce')
df_mask_for_unit_price_NA=df['unit_price'].isna()
print(f'Количество пропусков в unit_price после преобразования из строкового в числовой формат: {len(df.loc[df_mask_for_unit_price_NA])}')
print(f'Количество пропусков в unit_price после преобразования из строкового в числовой формат в исходном (где не удаляли дубликаты): {df_raw['unit_price'].isna().sum()}')
print(df.dtypes)

print(f'После всех преобразований в таблице осталось {len(df)} строк')
```
