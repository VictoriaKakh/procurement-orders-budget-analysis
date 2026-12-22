```python
#4 этап ОБЪЕДИНЕНИЕ
#Загрузим новый файл, сделаем сразу копию на всякий случай
df_suppliers=pd.read_csv(r"raw_data/suppliers.csv")
df_suppliers_raw = df_suppliers.copy()
#проверим уникальность ключей по ключу объеднинения suppliers.Вывод:они уникальны, потому что any нашел ни одного True
print(df_suppliers['supplier'].duplicated().any())
#я помню, то название поставщиков в df_final имеют странное написание. Сделаем здесь также, чтобы не было сюрпризов
df_suppliers['supplier']=df_suppliers['supplier'].str.strip().str.lower()
print(df_suppliers)
print(df_suppliers.dtypes)
#обеъеднинение
merge_table=pd.merge(df_final,df_suppliers, on='supplier', how='left', validate='many_to_one')
print(f'{len(merge_table)} строк после объединения')
#все ли поставщики из df_final нашлись в df_suppliers Проверим сделав множество названий из каждой таблицу и вычитание множеств
set1=set(df_final['supplier'].values.tolist())
print(set1)
set2=set(df_suppliers['supplier'].values.tolist())
print(set2)
print(set1-set2)
print(merge_table.columns.tolist())
#сколько заказов шло на каждый склад.
#приведем все склады к одному виды
tableA=merge_table['warehouses'].value_counts().reset_index()
listA=tableA['warehouses'].values.tolist()
listB=tableA['count'].values.tolist()
s=0
for i in range(len(listA)):
    for j in range(len(listB)):
        if i==j:
            l=listA[i].split()
            a=len(l)*listB[j]
            s+=a
print(s)
merge_table['warehouses']=merge_table['warehouses'].str.replace(',', '', regex=False)
merge_table['warehouses']=merge_table['warehouses'].str.split()
merge_table=merge_table.explode('warehouses').reset_index(drop=True)
print(merge_table['warehouses'].value_counts())
print(f'В исходной таблице {s} вариаций складов, после применения explode {merge_table['warehouses'].value_counts().sum()} строк, равенство высказываний дает {merge_table['warehouses'].value_counts().sum()==s}')

merge_table_warehouse=merge_table.groupby('warehouses',as_index=False).agg(total_orders=('order_id','count'))
print(merge_table_warehouse)
peremennaya=(merge_table[['order_id','warehouses']].value_counts().reset_index())['count'].max()
print(peremennaya)
```
