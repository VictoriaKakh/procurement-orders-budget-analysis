import pandas as pd

df=pd.read_csv("raw_data/purchases_raw.csv")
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

#Перейдем к созданию новых признаков 3 этап
#Расчет total
df_final=df.copy()
df_final['total']=df_final['quantity']*df_final['unit_price']
print(f'Число пропусков в таблице total: {df_final['total'].isna().sum()}, что является суммой числа пропусков в столбце quantity: {only_with_na["quantity"]} и unit_price: {len(df.loc[df_mask_for_unit_price_NA])}')
print(f'Число строк в total: {len(df_final["total"])}')
#Расчет delay_days, показывает на сколько дней фактическая дата поставки отличается от плановой. Будем считать только для тех у кого статус доставлен
df_final['delay_days']=(df_final['actual_date'] - df_final['planned_date']).dt.total_seconds()/86400
print(f'Количество пропусков в delay_days: {df_final['delay_days'].isna().sum()} шт и количество всего поставок с известной фактической датой: {df_final['delay_days'].value_counts().sum()} шт')
print(df_final['delay_days'].value_counts())
#посчитаем сколько пришло доставок вовремя
mask_intime=df_final['delay_days']==0.0
print(f'{mask_intime.sum()} шт поставок пришло вовремя и это {round((mask_intime.sum()/(len(df_final)-df_final['delay_days'].isna().sum())*100),2)} % от общего числа поставок')
#посчитаем сколько пришло доставок раньше срока
mask_earlier=df_final['delay_days']<0
print(f'{mask_earlier.sum()} шт поставок пришло раньше срока и это {round((mask_earlier.sum()/(len(df_final)-df_final['delay_days'].isna().sum())*100),2)} % от общего числа поставок')
#посчитаем сколько пришло доставок позже срока
mask_later=df_final['delay_days']>0
print(f'{mask_later.sum()} шт поставок пришло позже срока и это {round((mask_later.sum()/(len(df_final)-df_final['delay_days'].isna().sum())*100),2)} % от общего числа поставок')
#посчитаем сколько поставок пришло позднее на неделю
mask_later7=df_final['delay_days']>7
print(f'{mask_later7.sum()} шт поставок задержалось на неделю и больше и это {round((mask_later7.sum()/(len(df_final)-df_final['delay_days'].isna().sum())*100),2)} % от общего числа поставок или  {round((mask_later7.sum()/mask_later.sum()*100),2)} % среди опоздавших заказов')
#посмотрим кто имеет статус отменен среди всех задержек
mask_later_cancel=(df_final['delay_days']>0)&(df_final['status']=='отменён')
print(f'{mask_later_cancel.sum()} шт доставок задержались, но при этом были отменены')
#посмотрим распределние среди опоздавших какие там есть поставщики
subset_later_supplier=df_final.loc[mask_later]
print(subset_later_supplier['supplier'].value_counts())
mask_delay_days=df_final['delay_days'].isna()
print(df_final.loc[~mask_delay_days,'supplier'].value_counts())
print(round((subset_later_supplier['supplier'].value_counts()/df_final.loc[~mask_delay_days,'supplier'].value_counts())*100,2).sort_values()) #доля опозданий для каждого поставщика
#посмотрим распределние среди опоздавших какие там есть категории
subset_later_category=df_final.loc[mask_later]
print(subset_later_category['category'].value_counts())
print(df_final.loc[~mask_delay_days,'category'].value_counts())
print(round((subset_later_category['category'].value_counts()/df_final.loc[~mask_delay_days,'category'].value_counts())*100,2).sort_values())

#посмотрим еще про поставщики+категории
subset_suppl_cat=df_final.loc[~df_final['delay_days'].isna()] #табличка без пропусков
mask_lat_suppl=subset_suppl_cat['delay_days']>0
subset_suppl_cat_delay=subset_suppl_cat.loc[mask_lat_suppl]  #создали табличку, где есть задержка и нет пропусков
result_NaN=subset_suppl_cat.groupby(['category','supplier'], as_index=False).agg(general_number_of_del=('delay_days','count')
                                                                             ).sort_values('supplier')
result_NaN_delay=subset_suppl_cat_delay.groupby(['category','supplier'], as_index=False).agg(delay_del=('delay_days','count')
                                                                             ).sort_values('supplier')

final_result=pd.merge(result_NaN,result_NaN_delay, on=['category','supplier'], how='left')
final_result['delay_del']=final_result['delay_del'].astype('Int64')
final_result['% of delivery']=round((final_result['delay_del']/final_result['general_number_of_del']*100),2)
final_result['rank']=final_result.groupby(['category'])['% of delivery'].rank(ascending=False)
print(len(result_NaN), len(result_NaN_delay))
print(final_result)

#Плюс флаг is_late (опоздание больше 0 дней).
df_final['is_late'] = pd.Series(index=df_final.index, dtype=pd.BooleanDtype())
mask_later_NaN=df_final['delay_days']>0
mask_not_later=df_final['delay_days']<=0
mask_NaN_delay_days=df_final['delay_days'].isna()
df_final.loc[mask_NaN_delay_days,'is_late']=pd.NA
df_final.loc[mask_later_NaN,'is_late']=True
df_final.loc[mask_not_later,'is_late']=False
print(df_final['is_late'].value_counts(dropna=False))

# Выделим Год, месяц и день недели заказа (dt).
df_final['month']=df_final['order_date'].dt.month
df_final['year']= df_final['order_date'].dt.year
df_final['dow']=df_final['order_date'].dt.day_of_week

# Флаг is_urgent: в комментарии есть слово «срочно» в любом регистре (str.contains)

mask_isurgent=df_final['comment'].isna()
subset_isurgent=df_final[~mask_isurgent]
subset_isurgent['is_urgent']=subset_isurgent['comment'].str.contains('срочно', regex=False)
df_final['is_urgent']=subset_isurgent['is_urgent']
#print(df_final['is_urgent'].value_counts(dropna=False))
#print(df_raw['comment'].value_counts(dropna=False))
#print(df_final['comment'].value_counts(dropna=False))
#print(len(df_final))

df_final['is_urgent1'] = pd.Series(index=df_final.index, dtype=pd.BooleanDtype())
mask_is_urgent=df_final['comment'].str.contains('срочно', regex=False)
mask_is_urgent_NA=df_final['comment'].isna()
mask_not_urgentnotNA=(~mask_is_urgent_NA)&(~mask_is_urgent)
df_final.loc[mask_is_urgent_NA,'is_urgent1']=pd.NA
df_final.loc[mask_is_urgent,'is_urgent1']=True
df_final.loc[mask_not_urgentnotNA,'is_urgent1']=False
print(df_final['is_urgent1'].value_counts(dropna=False))

df_final_copy=df_final.copy() #на всякий случай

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

#5 этап.Анализ бюджета и расходов
#анализируем количество заказов, общую сумму закупок
df_final_no_otmena=df_final.loc[(df_final['status']!='отменён')&(df_final['quantity']!=9999)] #эту таблицу можно вставить в строку ниже если надо Не учитывать отмененные заказы
#создадим аналитическую выборку без 3 заказов с 9999
df_final_no9999=df_final.loc[df_final['quantity']!=9999]
analisys_orders=df_final_no9999.groupby('supplier', as_index=False).agg(number_of_orders=('order_id','count'),
                                                                   sum_orders=('total','sum')
                                                                  ).sort_values('sum_orders')
print(analisys_orders)
#создадим таблицу где заполнены все акт даты
df_mask_actual_date_na=(~df_final['delay_days'].isna())&(df_final['delay_days']>0)
df_actual_date_without_na=df_final.loc[df_mask_actual_date_na]
analisys_delay_days=df_actual_date_without_na.groupby('supplier', as_index=False).agg(mean_delay_days=('delay_days','mean'))
analisys_delay_days['mean_delay_days']=round(analisys_delay_days['mean_delay_days'],2)

#расчет доли
table_mask_no_na=df_final.loc[~df_final['delay_days'].isna()]
table_mask_no_na_delay=table_mask_no_na.loc[table_mask_no_na['delay_days']>0]

result4_NaN=table_mask_no_na.groupby('supplier',as_index=False).agg(general_number_of_orders=('delay_days', 'count')).sort_values('supplier')
result4_Nan_delay=table_mask_no_na_delay.groupby('supplier',as_index=False).agg(number_of_delay_orders=('delay_days', 'count')).sort_values('supplier')
result4=pd.merge(result4_NaN,result4_Nan_delay, on='supplier', how='inner')
result4['% of d_delivery']=round(result4['number_of_delay_orders']/result4['general_number_of_orders'],4)*100
result4_final=pd.merge(result4, analisys_delay_days, on='supplier', how='inner')
anaylisys_orders_delay_days=pd.merge(analisys_orders, result4_final, on='supplier', how='inner').sort_values('sum_orders')
print(anaylisys_orders_delay_days[['supplier', 'sum_orders', '% of d_delivery', 'mean_delay_days']])

#сводная таблица отделов и категорий
df_final_no_totalNAN=df_final.loc[~df_final['total'].isna()]

pivottable_df=pd.pivot_table(df_final_no_totalNAN, index='department', columns='category', values='total', aggfunc='sum') #Учитывает все заказы, в том числе три заказа с quantity = 9999 и отмененные
print(pivottable_df)  #1 таблица для анализа

#найдем всю инфу для 9999
tablewithout999=df_final_no_totalNAN.loc[df_final_no_totalNAN['quantity']!=9999]
##Исключает три заказа с quantity = 9999
pivottable_df_without9999=pd.pivot_table(tablewithout999, index='department', columns='category', values='total', aggfunc='sum') #Исключает три заказа с quantity = 9999
#print(pivottable_df_without9999)
pivottable_df_without9999['summa']=pivottable_df_without9999.sum(axis=1)
pivottable_df_without9999['% IT-услуги']=round((pivottable_df_without9999['IT-услуги']/pivottable_df_without9999['summa'])*100,2)
pivottable_df_without9999['% Канцтовары']=round((pivottable_df_without9999['Канцтовары']/pivottable_df_without9999['summa'])*100,2)
pivottable_df_without9999['% Мебель']=round((pivottable_df_without9999['Мебель']/pivottable_df_without9999['summa'])*100,2)
pivottable_df_without9999['% Металлопрокат']=round((pivottable_df_without9999['Металлопрокат']/pivottable_df_without9999['summa'])*100,2)
pivottable_df_without9999['% Оргтехника']=round((pivottable_df_without9999['Оргтехника']/pivottable_df_without9999['summa'])*100,2)
pivottable_df_without9999['% Хозтовары']=round((pivottable_df_without9999['Хозтовары']/pivottable_df_without9999['summa'])*100,2)
with pd.option_context('display.max_columns', None, 'display.max_colwidth', None):  #2 таблица для анализа
    print(pivottable_df_without9999)
#print(pivottable_df_without9999.sum().sort_values()) #сумма по категориям

#Доля каждого заказа в расходах своего отдела за месяц и год
#вычислим общие расходы отдела за соответствующий месяц
#уберем значения c 9999: tablewithout999 (РАНЕЕ БЫЛА ТАБЛИЦА df_final_no_totalNAN)

tablewithout999['total_spending_perdep_permonth']=tablewithout999.groupby(['department','year','month'],as_index=False)['total'].transform('sum')
#доля каждого заказа в общих расходах своего отдела за месяц и год.
tablewithout999['Share']=round((tablewithout999['total']/tablewithout999['total_spending_perdep_permonth'])*100,2)
tablewithout999['rank']=tablewithout999.groupby(['department','year','month'])['Share'].rank(ascending=False)
with pd.option_context('display.max_columns', None, 'display.max_colwidth', None, 'display.max_rows', None):
    print(tablewithout999.sort_values('Share')[['department','month','year','quantity','total','Share', 'rank']])
print(tablewithout999['department'].loc[tablewithout999['Share']==100])
print(len(tablewithout999))
#посмотрим инфу о заказах у которых  доля больше 30 но меньше 100:
mask30_100=(tablewithout999['Share']<100)&(tablewithout999['Share']>=30)
tablewithout999=tablewithout999.sort_values(['Share','department'])
with pd.option_context('display.max_columns', None, 'display.max_colwidth', None, 'display.max_rows', None):
    print(tablewithout999[['order_id','department','month','year','quantity','total','Share', 'rank']].loc[mask30_100])

#В каком отделе чаще всего встречаются заказы с долей больше 30%. Распределение крупных заказов по отделам
tablewithout999_and30_100=tablewithout999.loc[mask30_100]
print(len(tablewithout999_and30_100))
tablewithout999_and30_100['unknown']=tablewithout999_and30_100.groupby('department', as_index=False)['order_id'].transform('count') #модно еще по годам сгруппировать.
with pd.option_context('display.max_columns', None, 'display.max_colwidth', None, 'display.max_rows', None):
    print(tablewithout999_and30_100.sort_values(['year', 'month'])[['department','year','month','quantity','total','Share', 'rank','unknown']])

#теперь сделаем через групп чтоб осталось ровно 6 департментов. Посмотрим на распределение крупных долей
tablewithout999_and30_100_part=tablewithout999_and30_100.groupby(['department'], as_index=False)['order_id'].count()
tablewithout999_and30_100_part['number_of_orders_between30and100']=tablewithout999_and30_100_part['order_id']
#посчитаем сколько заказов в каждом отделе включая отмененные (но без пропусков и 9999)
tablewithout999_part=tablewithout999.groupby('department', as_index=False)['order_id'].count()
tablewithout999_part['number_of_orders']=tablewithout999_part['order_id']
merge_table_orders=pd.merge(tablewithout999_part,tablewithout999_and30_100_part,on='department', how='inner')
merge_table_orders=merge_table_orders[['department','number_of_orders','number_of_orders_between30and100']]
merge_table_orders['share']=round(merge_table_orders['number_of_orders_between30and100']/merge_table_orders['number_of_orders']*100,2)
print(merge_table_orders[['department', 'share']])

#Помесячная динамика и скользящее среднее
#берем таблицу без пропусков и 9999, но с отменами
month_spending=tablewithout999.copy()
month_spending=month_spending.drop(['Share','warehouses', 'order_date_new','planned_date_new','actual_date_new','is_urgent','is_urgent1','rank', 'is_late','total_spending_perdep_permonth'],axis=1)
#print(month_spending.columns.tolist())
month_spending=month_spending.groupby(['month', 'year'],as_index=False).agg(month_sum=('total','sum'))
month_spending=month_spending.sort_values(['year','month'])
month_spending['roll_mean']=round(month_spending['month_sum'].rolling(window=3, min_periods=1).mean(),3)
month_spending['month_sum'] = month_spending['month_sum'].apply(lambda x: '{:,}'.format(x).replace(',', ' '))
month_spending['roll_mean'] = month_spending['roll_mean'].apply(lambda x: '{:,}'.format(x).replace(',', ' '))
with pd.option_context('display.max_rows', None):
    print(month_spending)

#Сравнение расходов с бюджетом (21 задание)
#Загрузим новый файл, сделаем сразу копию на всякий случай
df_budget=pd.read_csv(r"raw_data/budget_wide.csv")
df_budget_raw = df_budget.copy()
df_budget_lf=pd.melt(df_budget, id_vars=['department'],
                     value_vars=['2025-01', '2025-02', '2025-03', '2025-04','2025-05','2025-06','2025-07','2025-08','2025-09','2025-10','2025-11', '2025-12','2026-01','2026-02','2026-03','2026-04','2026-05','2026-06','2026-07','2026-08','2026-09','2026-10','2026-11'],
                     var_name='year_month',
                     value_name='budget'
                     )
df_budget_lf['year']=df_budget_lf['year_month'].str.split('-',expand=True)[0]
df_budget_lf['month']=df_budget_lf['year_month'].str.split('-',expand=True)[1]
df_budget_lf['year']=df_budget_lf['year'].astype('int64')
df_budget_lf['month']=df_budget_lf['month'].astype('int64')
df_budget_lf_pivot=df_budget_lf.groupby(['department','month','year'],as_index=False).agg(total_budget=('budget','sum'))
print(df_budget_lf_pivot)
#на основе tablewithout999 подготовим таблицу расходов у каждого отдела по месяцам
month_dep_spending=tablewithout999.copy()
month_dep_spending=month_dep_spending.drop(['order_id','order_date','dow','delay_days','Share','actual_date','planned_date','warehouses', 'status','comment','order_date_new','planned_date_new','actual_date_new','is_urgent','is_urgent1','rank', 'is_late','total_spending_perdep_permonth'],axis=1)
month_dep_spending=month_dep_spending.groupby(['department','month', 'year'],as_index=False).agg(expense=('total','sum'))
print(month_dep_spending)
merge_budget_expense=pd.merge(df_budget_lf_pivot,month_dep_spending, on=['year','month','department'], how='right')
print(len(merge_budget_expense))

merge_budget_expense['is_rich'] = pd.Series(index=merge_budget_expense.index, dtype=pd.BooleanDtype())
mask_is_rich_NA=merge_budget_expense['total_budget'].isna()
mask_rich=merge_budget_expense['expense']>merge_budget_expense['total_budget']
merge_budget_expense.loc[mask_rich,'is_rich']=True
merge_budget_expense.loc[~mask_rich,'is_rich']=False
merge_budget_expense.loc[mask_is_rich_NA,'is_rich']=pd.NA
merge_budget_expense['deviation']=round(((merge_budget_expense['expense'] -merge_budget_expense['total_budget'])/merge_budget_expense['total_budget']*100),2)
merge_budget_expense['expense'] = round(merge_budget_expense['expense'],2).apply(lambda x: '{:,}'.format(x).replace(',', ' '))
merge_budget_expense['total_budget'] = round(merge_budget_expense['total_budget'],2).apply(lambda x: '{:,}'.format(x).replace(',', ' '))
print(merge_budget_expense.loc[merge_budget_expense['is_rich']==False])
print(merge_budget_expense['is_rich'].value_counts(dropna=False))
print(len(sorted(merge_budget_expense['deviation'].values.tolist())))
print(merge_budget_expense.loc[merge_budget_expense['is_rich']==False]) #где бюджет не превышен
