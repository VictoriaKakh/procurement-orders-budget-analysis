```python
#5 этап. Анализ бюджета и расходов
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
```
