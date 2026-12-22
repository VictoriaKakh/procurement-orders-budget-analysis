```python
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
```
