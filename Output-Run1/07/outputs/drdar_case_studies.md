# DR-DAR Qualitative Case Studies (BinDeObfBench Cross-Experiment)

## Case 1: `ext64b_r_offset` (Malware / UNKNOWN / O0)
- **Broken Decompiler Artifact Flag:** `False` | Obf LOC: `16`

### Obfuscated IDA Pseudocode (Input)
```c
unsigned __int64 __fastcall sub_493590(unsigned __int8 *a1)
{
  unsigned __int64 v1; // r10
  unsigned __int64 v2; // rdi
  unsigned __int64 v3; // rdi
  unsigned __int64 v4; // r14
  unsigned __int64 v5; // rsi
  unsigned __int64 v6; // r10

  v1 = ((unsigned __int64)a1[1] << 48) ^ ((unsigned __int64)*a1 << 56) | ((unsigned __int64)a1[1] << 48) & ((unsigned __int64)*a1 << 56);
  v2 = (unsigned __int64)a1[2] << 40;
  v3 = ((unsigned __int64)a1[3] << 32) ^ (~(~v2 | ~v1) | (v2 & 0x4610E3F1990838BLL | ~v2 & 0xFB9EF1C0E66F7C74LL) ^ (v1 & 0x4610E3F1990838BLL | ~v1 & 0xFB9EF1C0E66F7C74LL)) | ((unsigned __int64)a1[3] << 32) & (~(~v2 | ~v1) | (v2 & 0x4610E3F1990838BLL | ~v2 & 0xFB9EF1C0E66F7C74LL) ^ (v1 & 0x4610E3F1990838BLL | ~v1 & 0xFB9EF1C0E66F7C74LL));
  v4 = (a1[4] << 24) & 0xA5A291C3 | ~((unsigned __int64)a1[4] << 24) & 0x928C8C8C5A5D6E3CLL;
  v5 = ((unsigned __int64)a1[5] << 16) ^ (~(~((unsigned __int64)a1[4] << 24) | ~v3) | v4 ^ (v3 & 0x6D737373A5A291C3LL | ~v3 & 0x928C8C8C5A5D6E3CLL)) | ((unsigned __int64)a1[5] << 16) & (~(~((unsigned __int64)a1[4] << 24) | ~v3) | v4 ^ (v3 & 0x6D737373A5A291C3LL | ~v3 & 0x928C8C8C5A5D6E3CLL));
  v6 = ~(~((unsigned __int64)a1[6] << 8) | ~v5) | ((a1
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
unsignedlonglongfunc1(unsignedchar*input){unsignedlonglonga,b,c,d,e,f;a=((unsignedlonglong)input[0]<<56)|((unsignedlonglong)input[1]<<48);b=((unsignedlonglong)input[2]<<40)|((unsignedlonglong)input[3]<<32);c=((unsignedlonglong)input[4]<<24)|((unsignedlonglong)input[5]<<16);d=((unsignedlonglong)input[6]<<8)|((unsignedlonglong)input[7]);e=a^b^c^d;returne;}
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
unsigned long long _sub_493590(unsigned char *b){
unsigned long long v8;
unsigned long long v7;
unsigned long long v6;
unsigned long long v5;
unsigned long long v4;
unsigned long long v3;
unsigned long long v2;
unsigned long long v1;
unsigned long long v0;
unsigned long long edx_2;
unsigned long long edx_4;
unsigned long long edx_6;
unsigned long long edx_8;
unsigned long long edx_10;
unsigned long long edx_12;
unsigned long long edx_14;
unsigned long long edx_16;
unsigned long long edx_18;
unsigned long long edx_20;
unsigned long long edx_22;
unsigned long long edx_24;
unsigned long long edx_26;
unsigned long long edx_28;
unsigned long long edx_30;
unsigned long long edx_32;
unsigned long long edx_34;
unsigned long long edx_36;
unsigned long long edx_38;
unsigned long long edx_40;
unsigned long long edx_42;
unsigned long long edx_44;
unsigned long long edx_46;
unsigned long long edx_48;
unsigned long long edx_50;
unsigned long long edx_52;
unsigned long long edx_54;
unsigned long long
```

## Case 2: `sub_4011C0` (MultiLevel / BCF / O0)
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
int sub_4011C0(char *s1, char *s2)
{
  int v3;
  int v4;
  signed int v5;
  char *v6;
  char *v7;
  signed int v8;
  signed int v9;
  v4 = (signed int)s2;
  v3 = (signed int)s1;
  v8 = v9;
  if(g_dat <= 9) goto __CPROVER_DUMP_L2;

  if((g_dat - 1) * g_dat & 1) goto __CPROVER_DUMP_L21;
__CPROVER_DUMP_L2:
  v6 = (char *)v3;
  *((signed int *)(&v8)) = (signed int)v6;
  v7 = (char *)v4;
  *((signed int *)(&v9)) = (signed int)v7;
  v8 = strcmp((char *)*((signed int *)(&v8)), (char *)*((signed int *)(&v9)));
  if(g_dat <= 9) goto __CPROVER_DUMP_L8;

  if((g_dat - 1) * g_dat & 1) goto __CPROVER_DUMP_L8;
__CPROVER_DUMP_L21:
  v6 = (char *)v3;
  *((signed int *)(&v8)) = (signed int)v6;
  v7 = (char *)v4;
  *((signed int *)(&v9)) = (signed int)v7;
  goto __CPROVER_DUMP_L2;
__CPROVER_DUMP_L8:
  return v8;
}
```

## Case 3: `sub_4011B0` (MultiLevel / BCF / O0)
- **Broken Decompiler Artifact Flag:** `False` | Obf LOC: `110`

### Obfuscated IDA Pseudocode (Input)
```c
__int64 __fastcall sub_4013F0(int a1)
{
  int v1; // eax
  int *v2; // rcx
  int *v3; // rdi
  int *v4; // rax
  int *v5; // rdi
  int *v7; // rax
  int v8; // [rsp+0h] [rbp-70h] BYREF
  unsigned int v9; // [rsp+4h] [rbp-6Ch]
  bool v10; // [rsp+Bh] [rbp-65h]
  int v11; // [rsp+Ch] [rbp-64h]
  int v12; // [rsp+10h] [rbp-60h]
  int v13; // [rsp+14h] [rbp-5Ch]
  int v14; // [rsp+18h] [rbp-58h]
  bool v15; // [rsp+1Fh] [rbp-51h]
  __int64 v16; // [rsp+20h] [rbp-50h]
  bool v17; // [rsp+2Fh] [rbp-41h]
  int *v18; // [rsp+30h] [rbp-40h]
  int *v19; // [rsp+38h] [rbp-38h]
  int *v20; // [rsp+40h] [rbp-30h]
  int *v21; // [rsp+48h] [rbp-28h]
  unsigned int *v22; // [rsp+50h] [rbp-20h]
  int v23; // [rsp+5Ch] [rbp-14h]

  v23 = a1;
  if ( dword_4050BC >= 10 && ((((_BYTE)dword_405090 - 1) * (_BYTE)dword_405090) & 1) != 0 )
    goto LABEL_21;
  while ( 1 )
  {
    v8 = 0;
    v22 = (unsigned int *)&v8;
    v21 = &v8;
    v20 = &v8;
    v19 = &v8;
    v18 = &v8 - 4;
    if ( dword_4050BC < 10 || ((((_BYTE)dword_405090 - 1) * (_BYTE)dword_405090) & 1) == 0 )
      break;
LABEL_21:
    *(&v8 - 4) = 0;
    v8 = 0;
  }
  while ( 1 )
  {
    do
      v17 = *v20 < 6;
    while ( dword_4050BC >= 10 
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
intfunc1(int*arg1){int_=0;int*ret=&_;int*arg1_=&_;int*i=&_;int*sum=&_;int*tmp=arg1-4;while(1){bool_0=*i<6;if(!_0)break;*tmp=*arg1_/denominators[*i];bool_1=numerators[*i]<*tmp;if(_1){int_2=numerators[*i];}else{int_2=*tmp;};*tmp=_2;*arg1_-=denominators[*i]*(*tmp);*sum+=*tmp;}*ret=*sum==0;while(*ret==0){*i+=1;*ret=*sum==0;}}return*ret;}
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
int sub_4013F0(int a)
{
 int v7; int v8; int v5; int v6; int v3; int v4; char v9; int v10; int v11; int v12; int v13; int v14; int v15; int v16; int v17; char v18;
 signed int result;
 if ( (int) * ( (int*) (0x404094 + 12)) >= (int) 10) {
  if ( ( ((((* ( (int*) (0x404094) ) - 1) * * ( (int*) (0x404094) )) & 1) != 0) ) & (* ( (int*) (0x404094 + 12)) != 0) ) != 0)
   goto __40149E;
 }
 v14 = 0;
 v15 = & v14;
 v16 = & v14;
 v17 = & v14;
 v18 = 0;
 v13 = & v18;
 while (1) {
  v4 = * ( (int*) (0x404094 + 12)) >= (int) 10;
  if ( ( ((((* ( (int*) (0x404094) ) - 1) * * ( (int*) (0x404094) )) & 1) != 0) ) & (* ( (int*) (0x404094 + 12)) != 0) ) != 0) {
   v12 = * ( (int*) (0x404094 + 12)) >= (int) 10;
   if ( ( ((((* ( (int*) (0x404094) ) - 1) * * ( (int*) (0x404094) )) & 1) != 0) ) & (* ( (int*) (0x404094 + 12)) != 0) ) != 0)
    goto __401483;
  }
  v9 = * v17 < (int) 6;
  v10 = v9;
  if ( ( ((((* ( (int*) (0x404094) ) - 1) * * ( (int*) (0x404094) )) & 1) != 0) ) & (* ( (int*) (0x404094 + 12
```
