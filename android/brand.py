# name, mark and colours
P=[("none","#F2A93B",6,"M38,46 C38,18 70,18 70,46"),
   ("#FFFFFF",None,0,"M37,36 L54,32 L58,52 L41,56 Z"),
   ("#FFE1A8",None,0,"M54,31 L71,36 L66,56 L50,52 Z"),
   ("#F2A93B",None,0,"M29,46 H79 L74,80 Q73,86 67,86 H41 Q35,86 34,80 Z"),
   ("#D9542F",None,0,"M29,46 H79 L77,59 Q54,73 31,59 Z"),
   ("#FFFFFF",None,0,"M54,61 a4,4 0 1,0 0.1,0 Z")]
INK="#14463A"
def mark():
    body=''.join('<path fill="%s" %sd="%s"/>'%(f,'stroke="%s" stroke-width="%d" '%(st,w) if st else '',d) for f,st,w,d in P)
    return '<svg id="logo" viewBox="16 18 76 76" aria-hidden="true"><rect x="16" y="18" width="76" height="76" rx="17" fill="%s"/>%s</svg>'%(INK,body)
def vector():
    body=''.join('<path android:fillColor="%s" %sandroid:pathData="%s"/>'%('#00000000' if f=='none' else f,'android:strokeColor="%s" android:strokeWidth="%d" '%(st,w) if st else '',d) for f,st,w,d in P)
    return '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">%s</vector>'%body
