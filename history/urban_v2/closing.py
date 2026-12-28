from evidence import *
def main():
    selected=[r for r in collect(['loo0','loo1','holdout0','holdout1']) if r['off']=='learned']
    assert len(selected)==32 and len({join_key(r) for r in selected})==32
    confirm=collect(['selected0_1798444022447882843','selected1_1798444021940522347','repeat_main0_1798443973333096953'])
    assert len(confirm)==8
    table('06_repeat.csv',clean(confirm))
    table('06_selected.csv',summary(selected,'off')+summary(selected,'off target'))
if __name__=='__main__':main()
