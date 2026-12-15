import csv
from decimal import Decimal,InvalidOperation,localcontext
import io
from desk_files import checked_office,integer,literal

def table(source):
    extension=source.extension()
    if extension not in (".csv",".tsv"):raise ValueError("Use a CSV or TSV file.")
    reader=csv.reader(io.StringIO(source.text(),newline=""),delimiter="\t" if extension==".tsv" else ",",strict=True)
    try:
        header=next(reader,[])
        if not header or len(header)>128 or any(not k or len(k)>160 for k in header) or len(set(header))!=len(header):
            raise ValueError("Use unique nonempty column headers, up to 128 columns.")
        values=[]
        for r in reader:
            if not r:continue
            if len(r)!=len(header):raise ValueError(f"Column count changed near line {reader.line_num}.")
            if len(values)>=50_000:raise ValueError("The table exceeds 50,000 rows.")
            values.append(r)
    except csv.Error as e:raise ValueError("Invalid or oversized CSV field.") from e
    return header,values

def col(headers,name):
    if name not in headers:raise ValueError("Unknown column. Inspect the table headers.")
    return headers.index(name)

def displayed(row):
    return [s if len(s)<=220 else s[:219]+"…" for s in row]

def table_op(name,source,a):
    h,rs=table(source);base={**source.info(),"total_rows":len(rs)}
    if name=="inspect_table":
        cap=integer(a.get("limit",5),1,15);cols=min(12,len(h))
        return {**base,"headers":h,"sample_columns":h[:cols],"sample":[displayed(r[:cols]) for r in rs[:cap]],"sample_cells_clipped_at":220}
    if name=="filter_rows":
        c=col(h,a["column"]);needle=a["equals"]
        if not isinstance(needle,str):raise ValueError("Compare against the exact cell text.")
        columns=a.get("columns") or h[:8]
        if not isinstance(columns,list) or not 1<=len(columns)<=12:raise ValueError("Select up to 12 columns.")
        ids=[col(h,k) for k in columns];lim=integer(a.get("limit",10),1,25)
        matches=[(i,r) for i,r in enumerate(rs,1) if r[c]==needle]
        return {**base,"matches":len(matches),"columns":columns,"rows":[{"data_row":i,"cells":displayed([r[j] for j in ids])} for i,r in matches[:lim]],"more":len(matches)>lim}
    group=a.get("group_by");gi=col(h,group) if group is not None else None
    op=a["operation"]
    if op not in ("count","sum","min","max","mean"):raise ValueError("Use count, sum, min, max or mean.")
    idx=col(h,a["column"]) if op!="count" else None
    groups={}
    for r in rs:
        label=r[gi] if gi is not None else None
        if label not in groups and len(groups)>=150:raise ValueError("More than 150 groups; select a less granular grouping.")
        counter,blanks,nums=groups.setdefault(label,[0,0,[]]);groups[label][0]=counter+1
        if idx is None:continue
        raw=r[idx].strip()
        if not raw:groups[label][1]=blanks+1;continue
        try:n=Decimal(raw)
        except InvalidOperation as e:raise ValueError("The selected column contains nonnumeric text.") from e
        if not n.is_finite() or len(n.as_tuple().digits)>40 or abs(n.as_tuple().exponent)>80:raise ValueError("Use bounded finite decimal values.")
        nums.append(n)
    if not groups and gi is None:groups[None]=[0,0,[]]
    results=[]
    with localcontext() as context:
        context.prec=130
        for label,(count,blanks,ns) in groups.items():
            if op=="count":v=count
            elif not ns:v=None
            elif op=="sum":v=str(sum(ns))
            elif op=="mean":v=str(sum(ns)/len(ns))
            else:v=str(min(ns) if op=="min" else max(ns))
            results.append({"group":label,"rows":count,"blank_values":blanks,"result":v})
    return {**base,"operation":op,"groups":results}

def compare_keys(left,right,a):
    def keys(source,c):
        h,rs=table(source);i=col(h,c);out={}
        for row in rs:out[row[i]]=out.get(row[i],0)+1
        return out
    l=keys(left,a["left_column"]);r=keys(right,a["right_column"])
    def samples(values):
        v=sorted(values);return {"count":len(v),"sample":displayed(v[:12])}
    return {"left":left.info(),"right":right.info(),"shared_distinct":len(l.keys()&r.keys()),
            "left_only":samples(l.keys()-r.keys()),"right_only":samples(r.keys()-l.keys()),
            "duplicate_keys_left":samples(k for k,n in l.items() if n>1),"duplicate_keys_right":samples(k for k,n in r.items() if n>1)}

def workbook(name,source,a):
    if source.extension()!=".xlsx":raise ValueError("Choose an XLSX workbook.")
    from openpyxl import load_workbook
    from openpyxl.utils.cell import range_boundaries
    with checked_office(source):pass
    try:book=load_workbook(io.BytesIO(source.data),read_only=True,keep_links=False,data_only=False)
    except (ValueError,KeyError,TypeError,IndexError) as e:raise ValueError("Unreadable workbook.") from e
    try:
        if name=="list_worksheets":
            return {**source.info(),"sheets":[{"name":s.title,"rows":s.max_row,"columns":s.max_column} for s in book.worksheets]}
        sheet=a["sheet"]
        if sheet not in book.sheetnames:raise ValueError("Unknown sheet. Use list_worksheets.")
        try:x,y,X,Y=range_boundaries(literal(a["range"],28).upper())
        except (ValueError,TypeError) as e:raise ValueError("Use a bounded cell range such as A1:C6.") from e
        if None in (x,y,X,Y) or min(x,y)<1 or X<x or Y<y or X>16384 or Y>1_048_576 or (X-x+1)*(Y-y+1)>200:
            raise ValueError("Use a rectangular range containing up to 200 cells.")
        def scalar(v):
            if isinstance(v,str):return v if len(v)<=400 else v[:399]+"…"
            if isinstance(v,(int,float,bool)) or v is None:return v
            return v.isoformat() if hasattr(v,"isoformat") else str(v)
        rows=[[scalar(v) for v in r] for r in book[sheet].iter_rows(min_row=y,max_row=Y,min_col=x,max_col=X,values_only=True)]
        return {**source.info(),"sheet":sheet,"range":a["range"],"values":rows,"formula_mode":"formula text; no recalculation","string_cells_clipped_at":400}
    finally:book.close()
