#!/usr/bin/env python3
"""Bounded model checker for finite state machines."""
import sys
from itertools import product

class Model:
    def __init__(self):self.vars={};self.init=[];self.trans=[];self.props=[]
    def var(self,name,values):self.vars[name]=values
    def initial(self,pred):self.init.append(pred)
    def transition(self,pred):self.trans.append(pred)
    def property(self,pred,name=""):self.props.append((pred,name))
    def check(self,bound=20):
        # Get initial states
        names=sorted(self.vars.keys())
        domains=[self.vars[n] for n in names]
        states=[]
        for combo in product(*domains):
            s=dict(zip(names,combo))
            if all(p(s) for p in self.init):states.append(s)
        # BFS up to bound
        visited=[];trace=[]
        frontier=[(s,[s]) for s in states]
        for _ in range(bound):
            next_frontier=[]
            for s,path in frontier:
                for pred,name in self.props:
                    if not pred(s):return False,name,path
                for combo in product(*domains):
                    s2=dict(zip(names,combo))
                    if any(t(s,s2) for t in self.trans):
                        if s2 not in [p for p in path]:  # simple cycle check
                            next_frontier.append((s2,path+[s2]))
            frontier=next_frontier
            if not frontier:break
        return True,"",[]

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        m=Model()
        m.var("x",[0,1,2,3])
        m.initial(lambda s:s["x"]==0)
        m.transition(lambda s,s2:s2["x"]==(s["x"]+1)%4)
        m.property(lambda s:s["x"]>=0,"non-negative")
        ok,name,trace=m.check(10)
        assert ok,f"Failed: {name}"
        m2=Model()
        m2.var("x",[0,1,2])
        m2.initial(lambda s:s["x"]==0)
        m2.transition(lambda s,s2:s2["x"]==s["x"]+1)
        m2.property(lambda s:s["x"]<2,"x < 2")
        ok2,name2,trace2=m2.check(10)
        assert not ok2
        assert name2=="x < 2"
        assert any(s["x"]>=2 for s in trace2)
        print("All tests passed!")
    else:
        m=Model();m.var("x",[0,1,2,3]);m.initial(lambda s:s["x"]==0)
        m.transition(lambda s,s2:s2["x"]==(s["x"]+1)%4)
        m.property(lambda s:s["x"]<=3,"bounded")
        ok,n,t=m.check();print(f"Property holds: {ok}")
if __name__=="__main__":main()
