f = open('17.txt')
for s in f:
    s = [int(x) for x in s.split()]
    povt, nepovt = [], []
    mx = max(s)
    for x in s:
        if s.count(x) == 2:
            povt.append(x)
        if s.count(x) == 1:
            nepovt.append(x)
    if len(povt) == 4 and len(nepovt) == 3 and mx not in povt:
        sm = sum(s)
        print(sm)
        break

    

 











    
