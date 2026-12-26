"""Tez özetlerinin sayımı. Kalıplaşmış çatı genel türlerden gelir: tezde edilgen olağandır, kalıplaşma kanıtı değildir."""
import yol
import say,pickle,time
t=time.time(); K=say.kalip([g for g in say.G if g!='akademik']); R=say.say(['tez'],K=K); print(R['top'],{k:len(v) for k,v in R.items() if isinstance(v,dict)},f'{time.time()-t:.0f} sn'); pickle.dump(R,open('sayim_tez.pkl','wb'),protocol=4); pickle.dump({k:R[k] for k in('F','G','top')},open('sayim_tez_F.pkl','wb'),protocol=4)
