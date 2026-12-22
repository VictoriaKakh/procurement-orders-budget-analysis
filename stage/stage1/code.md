```python
import pandas as pd

df=pd.read_csv(r"C:\Users\ilya\Desktop\purchases_raw.csv")
df_raw = df.copy() #сразу делаем копию исходного файла на всякий случай
print(df.dtypes)
df_str=df.select_dtypes('str')
l_str=df_str.columns.tolist()  #я нашла все строковые столбцы
d={}
for i in l_str:
    d[i]=df_str[i].value_counts(dropna=False)
    #print(d[i])
#print(d)

#делаем проверку на дупликаты
duple_df=df.duplicated() #это новый Series с True/False по DF
duple_count=duple_df.sum() #количество дублей
print(f'На всю таблицу у нас полных дублей {duple_count}')
duple_df_false=df.duplicated(keep=False) #это специально, чтоб посмотреть сдвоенные, чтоб все двойники пошли отчет
duple=df.loc[duple_df_false] #посмотрели на все дубли
#посмотри на дубликаты по заказу
duple_df_order_id=df.duplicated(subset='order_id', keep='last')
duple_count_order_id=duple_df_order_id.sum()
print(f'На всю таблицу у нас дублей по order_id {duple_count_order_id}')
duple_order_id=df.loc[duple_df_order_id]

#теперь разбираемся с пропусками. Исследование пропусков
#считаем пропуски по всем колонкам
general_table_na=df.isna().sum()
mask_na=general_table_na!=0
only_with_na=general_table_na[mask_na]
print(only_with_na)
#посмотрим на строки где хранится actual_date
df_mask_actual_date_na=df['actual_date'].isna()
df_actual_date_na=df.loc[df_mask_actual_date_na]
#print(df_actual_date_na['status'].tolist())
#замена в cateory department пропусков на знаение "не заполнено" и проверка количества пропусков по сумме
df['category']=df['category'].fillna('Не заполнено')
df['department']=df['department'].fillna('Не заполнено')
print(f'Количество пропусков после замены {df['category'].isna().sum()}')
print(f'Количество пропусков после замены {df['department'].isna().sum()}')
#рассмотрим теперь пропуски для price quantity. Создадим отдельно таблицы
mask_quantity_na=df['quantity'].isna()
#print(df[mask_quantity_na])
mask_price_na=df['unit_price'].isna()
#print(df[mask_price_na])
mask_quantity_price_na=df[['quantity','unit_price']].isna().all(axis=1)
print(f'Количество пропусков одновременно и в quantity  и в unit_price: {len(df.loc[mask_quantity_price_na, ['quantity','unit_price']]) } шт')
#проверим почему пропусков в категории и количестве одинаково число 24.Дополнительно рассмотрим столбец с ценой, может и он имеет там пропуски
df_cat_quant=df[mask_quantity_na]
#print(df_cat_quant[['order_id','category', 'quantity', 'unit_price']])
print(f'Число пропусков в столбцу category = {only_with_na["category"]}, число пропусков в столбце quantity = {only_with_na["quantity"]}, при этом длина таблицы df_cat_quant = {len(df_cat_quant)}')
#теперь построим еще одну маску и ответим на вопрос Есть ли строки, в которых category = «Не заполнено», но quantity заполнен?
mask1=df['category']=='Не заполнено'
df_mask1=df[mask1]
print(df_mask1[['order_id','category', 'quantity', 'unit_price']])

#работа с числовыми колонками. Это по сути одна колонка quantity
df_number=df.select_dtypes(include='number')
#print(df_number)
max_q=df['quantity'].max()
min_q=df['quantity'].min()
mean_q=df['quantity'].mean()
print(f'Для единственного числового столбца quantity максимум = {max_q}, минимум = {min_q}, среднее = {round(mean_q,2)}')
mask_max_q=df['quantity']==max_q
df_max=df.loc[mask_max_q]
#print(df_max)
mask_min=df['quantity']<0
df_min=df.loc[mask_min,'quantity']
#print(df_min)
#найдем предудущее значение перед 9999, чтоб понять это аномалия или нет
df_without_max=df.loc[~mask_max_q]
max_q_without9999=df_without_max['quantity'].max()
print(f'Теперь максимальное значение без учета 9999 = {max_q_without9999}')
```
