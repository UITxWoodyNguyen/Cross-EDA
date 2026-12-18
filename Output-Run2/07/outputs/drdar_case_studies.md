# DR-DAR Qualitative Case Studies (BinDeObfBench Cross-Experiment)

## Case 1: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `222`

### Obfuscated IDA Pseudocode (Input)
```c
char **func0(char const   *paren_string , int *group_count ) 
{ 
  int length ;
  size_t tmp ;
  int level ;
  int capacity ;
  char **groups ;
  void *tmp___0 ;
  char *buffer ;
  void *tmp___1 ;
  int buffer_index ;
  int i ;
  char chr ;
  int tmp___2 ;
  int tmp___3 ;
  void *tmp___4 ;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *p17 ;
  int r18 ;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *p19 ;
  int r20 ;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *p21 ;
  unsigned long _TIG_FN_pfyO_4_func0_next ;

  {
  while (1) {
    __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-pfyO-1-func0--2":);
    {
    {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-pfyO-1-func0--1":);
      p17 = (struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct ));
      p17->next = p17;
      p17->prev = p17;
      _TIG_iO_pfyO_1_func0_1_opaque_list_1 = p17;
      r20 = rand();
      p21 = (struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct ));
      p21->data = 0 * r20;
      p21->next = _TIG_iO_pfyO_1_func0_1_opaque_list_1->next;
      p2
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
char**func0(constchar*str,int*len){inti;intj;intk;intl;intm;char**ret;char*s;intn;intp;intq;intr;charc;intd;{while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){
```

### AutoDecompiler Final Turn (2 turns, comp_ok=True, crash_absence=False)
```c
char** func0(char const *paren_string, int *group_count) {
  unsigned long _TIG_iO_pfyO_1_func0__i3;
  char chr;
  int length;
  size_t tmp;
  unsigned long _TIG_iO_pfyO_1_func0__i4;
  int buffer_index;
  unsigned long _TIG_iO_pfyO_1_func0__i5;
  char *buffer;
  unsigned long _TIG_iO_pfyO_1_func0__i6;
  int i;
  unsigned long _TIG_iO_pfyO_1_func0__i7;
  int level;
  unsigned long _TIG_iO_pfyO_1_func0__i8;
  char **groups;
  unsigned long _TIG_iO_pfyO_1_func0__i9;
  int capacity;
  unsigned long _TIG_iO_pfyO_1_func0__i10;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *_TIG_iO_pfyO_1_func0__i11;
  unsigned long _TIG_iO_pfyO_1_func0__i12;
  int tmp___0;
  unsigned long _TIG_iO_pfyO_1_func0__i13;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *_TIG_iO_pfyO_1_func0__i14;
  unsigned long _TIG_iO_pfyO_1_func0__i15;
  int tmp___1;
  unsigned long _TIG_iO_pfyO_1_func0__i16;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *_TIG_iO_pfyO_1_func0__i17;
  unsigned long _TIG_iO_pfyO_1_func0__i1
```

## Case 2: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `157`

### Obfuscated IDA Pseudocode (Input)
```c
int func0(int *operations , int size ) 
{ 
  int num ;
  int i ;
  struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *p5 ;
  int r6 ;
  struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *p7 ;
  int r8 ;
  struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *p9 ;
  unsigned long _TIG_FN_8GQY_4_func0_next ;

  {
  while (1) {
    __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-8GQY-1-func0--2":);
    {
    {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-8GQY-1-func0--1":);
      p5 = (struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct ));
      p5->next = p5;
      p5->prev = p5;
      _TIG_iO_8GQY_1_func0_1_opaque_list_1 = p5;
      r8 = rand();
      p9 = (struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct ));
      p9->data = 0 * r8;
      p9->next = _TIG_iO_8GQY_1_func0_1_opaque_list_1->next;
      p9->prev = _TIG_iO_8GQY_1_func0_1_opaque_list_1;
      (_TIG_iO_8GQY_1_func0_1_opaque_list_1->next)->prev = p9;
      _TIG_iO_8GQY_1_func0_1_opaque_list_1->next = p9;
      r6 = rand();
      p7 = (struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
intintfunc0(int*a,intn){inti;intj;intk;intl;intm;intn;into;intp;intq;intr;ints;intt;intu;intv;intw;intx;inty;intz;intaa;intab;intac;intad;intae;intaf;intag;intah;intai;intaj;intak;intal;intam;intan;intao;intap;intaq;intar;intas;intat;intau;intav;intaw;intax;intay;intaz;intba;intbb;intbc;intbd;intbe;intbf;intbg;intbh;intbi;intbj;intbk;intbl;intbm;intbn;intbo;intbp;intbq;intbr;intbs;intbt;intbu;intbv;intbw;intbx;intby;intbz;intca;intcb;intcc;intcd;intce;intcf;intcg;intch;intci;intcj;intck;intcl;intcm;intcn;intco;intcp;intcq;intcr;intcs;intct;intcu;intcv;intcw;intcx;intcy;intcz;intda;intdb;intdc;intdd;intde;intdf;intdg;intdh;intdi;intdj;intdk;intdl;intdm;intdn;intdo;intdp;intdq;intdr;intds;intdt;intdu;intdv;intdw;intdx;intdy;intdz;intea;inteb;intec;inted;intee;intef;integ;inteh;intei;intej;intek;intel;intem;inten;inteo;intep;inteq;inter;intes;intet;inteu;intev;intew;intex;intey;intez;intfa;intfb;intfc;intfd;intfe;intff;intfg;intfh;intfi;intfj;intfk;intfl;intfm;intfn;intfo;intfp;intfq;intf
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
int func0(int * operations , int size ) {
  struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *_TIG_iO_8GQY_1_func0_1_opaque_list_1;
  struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *_TIG_iO_8GQY_1_func0_1_opaque_ptr_2;
  struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *_TIG_iO_8GQY_1_func0_1_opaque_ptr_1;
  int r6;
  int num;
  int i;
  {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-8GQY-1-func0--2":);
      {
        {
          while (1) {
            __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-8GQY-1-func0--1":);
            _TIG_iO_8GQY_1_func0_1_opaque_list_1 = (struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_8GQY_1_func0_1_opaqueNodeStruct ));
            _TIG_iO_8GQY_1_func0_1_opaque_list_1->next = _TIG_iO_8GQY_1_func0_1_opaque_list_1;
            _TIG_iO_8GQY_1_func0_1_opaque_list_1->prev = _TIG_iO_8GQY_1_func0_1_opaque_list_1;
            _TIG_iO_8GQY_1_func0_1_opaque_ptr_1 = _TIG_iO_8GQY_1_func0_1_opaque_lis
```

## Case 3: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `141`

### Obfuscated IDA Pseudocode (Input)
```c
int func0(float *numbers , int size , float threshold ) 
{ 
  int i ;
  int j ;
  double tmp ;
  struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *p7 ;
  int r8 ;
  struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *p9 ;
  int r10 ;
  struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *p11 ;
  unsigned long _TIG_FN_0Yxn_4_func0_next ;

  {
  while (1) {
    __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-0Yxn-1-func0--2":);
    {
    {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-0Yxn-1-func0--1":);
      p7 = (struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct ));
      p7->next = p7;
      p7->prev = p7;
      _TIG_iO_0Yxn_1_func0_1_opaque_list_1 = p7;
      r10 = rand();
      p11 = (struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct ));
      p11->data = 0 * r10;
      p11->next = _TIG_iO_0Yxn_1_func0_1_opaque_list_1->next;
      p11->prev = _TIG_iO_0Yxn_1_func0_1_opaque_list_1;
      (_TIG_iO_0Yxn_1_func0_1_opaque_list_1->next)->prev = p11;
      _TIG_iO_0Yxn_1_func0_1_opaque_list_1->next = p11;
      r8 = rand();
      p9 = (struct
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
intintfunc0(float*x,intN,floatdx){inti;intj;doublesum;intk=0;intl=0;{while(1){{while(1){{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{{
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
int func0(float *numbers , int size , float threshold ) {
  struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *_TIG_iO_0Yxn_1_func0_1_opaque_list_1;
  struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *_TIG_iO_0Yxn_1_func0_1_opaque_ptr_2;
  struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *_TIG_iO_0Yxn_1_func0_1_opaque_ptr_1;
  int i;
  int j;
  double diff;
  {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-0Yxn-1-func0--2":);
      {
        {
          while (1) {
            __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-0Yxn-1-func0--1":);
            _TIG_iO_0Yxn_1_func0_1_opaque_list_1 = (struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_0Yxn_1_func0_1_opaqueNodeStruct ));
            _TIG_iO_0Yxn_1_func0_1_opaque_list_1->next = _TIG_iO_0Yxn_1_func0_1_opaque_list_1;
            _TIG_iO_0Yxn_1_func0_1_opaque_list_1->prev = _TIG_iO_0Yxn_1_func0_1_opaque_list_1;
            i = rand();
            struct _TIG_iO_0Yxn_1_func0_
```

## Case 4: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `69`

### Obfuscated IDA Pseudocode (Input)
```c
float func0(float number ) 
{ 
  struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct *p2 ;
  int r3 ;
  struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct *p4 ;
  int r5 ;
  struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct *p6 ;
  unsigned long _TIG_FN_8kXR_4_func0_next ;

  {
  while (1) {
    __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-8kXR-1-func0--2":);
    {
    {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-8kXR-1-func0--1":);
      p2 = (struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct ));
      p2->next = p2;
      p2->prev = p2;
      _TIG_iO_8kXR_1_func0_1_opaque_list_1 = p2;
      r5 = rand();
      p6 = (struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct ));
      p6->data = 0 * r5;
      p6->next = _TIG_iO_8kXR_1_func0_1_opaque_list_1->next;
      p6->prev = _TIG_iO_8kXR_1_func0_1_opaque_list_1;
      (_TIG_iO_8kXR_1_func0_1_opaque_list_1->next)->prev = p6;
      _TIG_iO_8kXR_1_func0_1_opaque_list_1->next = p6;
      r3 = rand();
      p4 = (struct _TIG_iO_8kXR_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_8k
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
floatfunc0(floatx){unsignedlongiO;{while(1){__asm__volatile("##_ANNOTATION_INITIALREGION_-TIG-iO-8kXR-1-func0--2");{while(1){__asm__volatile("##_ANNOTATION_ATOMICREGION_-TIG-iO-8kXR-1-func0--1");{structnode*new_node=malloc(sizeof(structnode));new_node->next=new_node;new_node->prev=new_node;head=new_node;intr=rand();structnode*new_node1=malloc(sizeof(structnode));new_node1->data=0*r;new_node1->next=head->next;new_node1->prev=head;head->next->prev=new_node1;head->next=new_node1;intri=rand();structnode*new_node2=malloc(sizeof(structnode));new_node2->data=1*ri;new_node2->next=head->next;new_node2->prev=head;head->next->prev=new_node2;head->next=new_node2;tail=head->next;tail1=tail;}}break;}}break;}{iO=0;}}while(1){switch(iO){case0:;{if(tail==tail1){iO=1;}}break;case1:;{returnx-(int)x;}break;case3:;{return1.34517924495f;}break;default:;break;}return0.0f;}return0.0f;}
```

## Case 5: `func0` (MultiLevel / FLA_MBA_Opaque / O1)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `222`

### Obfuscated IDA Pseudocode (Input)
```c
char **func0(char const   *paren_string , int *group_count ) 
{ 
  int length ;
  size_t tmp ;
  int level ;
  int capacity ;
  char **groups ;
  void *tmp___0 ;
  char *buffer ;
  void *tmp___1 ;
  int buffer_index ;
  int i ;
  char chr ;
  int tmp___2 ;
  int tmp___3 ;
  void *tmp___4 ;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *p17 ;
  int r18 ;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *p19 ;
  int r20 ;
  struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *p21 ;
  unsigned long _TIG_FN_pfyO_4_func0_next ;

  {
  while (1) {
    __asm__ volatile ("##_ANNOTATION_INITIALREGION_-TIG-iO-pfyO-1-func0--2":);
    {
    {
    while (1) {
      __asm__ volatile ("##_ANNOTATION_ATOMICREGION_-TIG-iO-pfyO-1-func0--1":);
      p17 = (struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct ));
      p17->next = p17;
      p17->prev = p17;
      _TIG_iO_pfyO_1_func0_1_opaque_list_1 = p17;
      r20 = rand();
      p21 = (struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct *)malloc(sizeof(struct _TIG_iO_pfyO_1_func0_1_opaqueNodeStruct ));
      p21->data = 0 * r20;
      p21->next = _TIG_iO_pfyO_1_func0_1_opaque_list_1->next;
      p2
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
char**func0(constchar*str,int*len){inti;intj;intk;intl;intm;char**ret;char*s;intn;intp;intq;intr;charc;intd;{while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){while(1){
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
char** func0(char const *paren_string , int *group_count ) {
  unsigned long _TIG_iO_pfyO_1_func0__i2 ;
  unsigned short _TIG_iO_pfyO_1_func0__i3 ;
  char **groups ;
  size_t tmp ;
  int length ;
  unsigned long _TIG_iO_pfyO_1_func0__i4 ;
  unsigned long _TIG_iO_pfyO_1_func0__i5 ;
  unsigned short _TIG_iO_pfyO_1_func0__i6 ;
  unsigned short _TIG_iO_pfyO_1_func0__i7 ;
  int capacity ;
  unsigned long _TIG_iO_pfyO_1_func0__i8 ;
  char *buffer ;
  unsigned long _TIG_iO_pfyO_1_func0__i9 ;
  unsigned short _TIG_iO_pfyO_1_func0__i10 ;
  int level ;
  unsigned long _TIG_iO_pfyO_1_func0__i11 ;
  unsigned long _TIG_iO_pfyO_1_func0__i12 ;
  unsigned long _TIG_iO_pfyO_1_func0__i13 ;
  unsigned short _TIG_iO_pfyO_1_func0__i14 ;
  char chr ;
  unsigned long _TIG_iO_pfyO_1_func0__i15 ;
  unsigned long _TIG_iO_pfyO_1_func0__i16 ;
  int i ;
  unsigned long _TIG_iO_pfyO_1_func0__i17 ;
  unsigned long _TIG_iO_pfyO_1_func0__i18 ;
  unsigned long _TIG_iO_pfyO_1_func0__i19 ;
  unsigned short _TIG_iO_pfyO_1
```

## Case 6: `sub_4011C0` (MultiLevel / BCF / O0)
- **Broken Decompiler Artifact Flag:** `False` | Obf LOC: `22`

### Obfuscated IDA Pseudocode (Input)
```c
__int64 __fastcall sub_4011C0(__int64 a1, __int64 a2)
{
  __int64 v3; // [rsp+0h] [rbp-20h]
  __int64 v4; // [rsp+8h] [rbp-18h]
  __int64 v5; // [rsp+10h] [rbp-10h]

  v5 = a1;
  v4 = a2;
  if ( dword_404078 >= 10 && ((((_BYTE)dword_40405C - 1) * (_BYTE)dword_40405C) & 1) != 0 )
    goto LABEL_4;
  while ( 1 )
  {
    *(&v3 - 2) = v5;
    *(&v3 - 2) = v4;
    HIDWORD(v3) = strcmp(*(const char **)*(&v3 - 2), *(const char **)*(&v3 - 2));
    if ( dword_404078 < 10 || ((((_BYTE)dword_40405C - 1) * (_BYTE)dword_40405C) & 1) == 0 )
      break;
LABEL_4:
    v3 = v5;
    *(&v3 - 2) = v4;
  }
  return HIDWORD(v3);
}

```

### SK2Decompile Phase 1 IR vs Phase 2
```c
intfunc1(char*a,char*b){intc;{struct1s;s.a=a;s.b=b;if(g_cont>=10){if(((g_r-1)*g_r)%2!=0){gotoendlabel3;}}while(1){c=strcmp(s.a->s,s.b->s);if(g_cont<10){gotoendlabel3;}if(((g_r-1)*g_r)%2==0){gotoendlabel3;}}endlabel3:;}returnc;}
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
int sub_4011C0(char *s, char *a2)
{
 int v3;
 int v4;
 signed int v5;
 char *v6;
 char *v7;

 if (dwArg008 >= 0x0A && (((((unsigned char) dwArg004 - 1) & ((unsigned char) dwArg004)) & 1) != 0))
  goto loc_401215;
loc_4011C0:
 v3 = (int)s;
 v4 = *((char **)v3);
 v5 = (signed int)a2;
 *((char **)&v7 - 1) = a2;
 v6 = *(char **)(a2 + 0);
 v3 = strcmp((const char *)v4, (const char *)v6);
 if (dwArg008 >= 0x0A && (((((unsigned char) dwArg004 - 1) & ((unsigned char) dwArg004)) & 1) != 0))
  goto loc_40123F;
 return v3;
loc_401215:
 v6 = s;
 *((char **)&v7 - 1) = a2;
 if (dwArg008 >= 0x0A && (((((unsigned char) dwArg004 - 1) & ((unsigned char) dwArg004)) & 1) != 0))
  goto loc_4011C0;
 return v3;
loc_40123F:
 s = a2;
 *((char **)&v7 - 1) = v6;
 goto loc_4011C0;
}
```
