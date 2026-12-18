# DR-DAR Qualitative Case Studies (BinDeObfBench Cross-Experiment)

## Case 1: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `1`

### Obfuscated IDA Pseudocode (Input)
```c
/* ANGR_DECOMPILE_FAILED */
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
voidfunc1(intarg1){intvar183=0;intvar184=0;intvar185=0;intvar186=0;intvar187=0;intvar188=0;intvar189=0;intvar190=0;intvar191=0;intvar192=0;intvar193=0;intvar194=0;intvar195=0;intvar196=0;intvar197=0;intvar198=0;intvar199=0;intvar200=0;intvar201=0;intvar202=0;intvar203=0;intvar204=0;intvar205=0;intvar206=0;intvar207=0;intvar208=0;intvar209=0;intvar210=0;intvar211=0;intvar212=0;intvar213=0;intvar214=0;intvar215=0;intvar216=0;intvar217=0;intvar218=0;intvar219=0;intvar220=0;intvar221=0;intvar222=0;intvar223=0;intvar224=0;intvar225=0;intvar226=0;intvar227=0;intvar228=0;intvar229=0;intvar230=0;intvar231=0;intvar232=0;intvar233=0;intvar234=0;intvar235=0;intvar236=0;intvar237=0;intvar238=0;intvar239=0;intvar240=0;intvar241=0;intvar242=0;intvar243=0;intvar244=0;intvar245=0;intvar246=0;intvar247=0;intvar248=0;intvar249=0;intvar250=0;intvar251=0;intvar252=0;intvar253=0;intvar254=0;intvar255=0;intvar256=0;intvar257=0;intvar258=0;intvar259=0;intvar260=0;intvar261=0;intvar262=0;intvar263=0;intvar264
```

### AutoDecompiler Final Turn (2 turns, comp_ok=True, crash_absence=False)
```c
void func0(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
} void __attribute__((noinline)) __cpm__exit(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
}
```

## Case 2: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `1`

### Obfuscated IDA Pseudocode (Input)
```c
/* ANGR_DECOMPILE_FAILED */
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
voidfunc1(intarg1){intvar183=0;intvar184=0;intvar185=0;intvar186=0;intvar187=0;intvar188=0;intvar189=0;intvar190=0;intvar191=0;intvar192=0;intvar193=0;intvar194=0;intvar195=0;intvar196=0;intvar197=0;intvar198=0;intvar199=0;intvar200=0;intvar201=0;intvar202=0;intvar203=0;intvar204=0;intvar205=0;intvar206=0;intvar207=0;intvar208=0;intvar209=0;intvar210=0;intvar211=0;intvar212=0;intvar213=0;intvar214=0;intvar215=0;intvar216=0;intvar217=0;intvar218=0;intvar219=0;intvar220=0;intvar221=0;intvar222=0;intvar223=0;intvar224=0;intvar225=0;intvar226=0;intvar227=0;intvar228=0;intvar229=0;intvar230=0;intvar231=0;intvar232=0;intvar233=0;intvar234=0;intvar235=0;intvar236=0;intvar237=0;intvar238=0;intvar239=0;intvar240=0;intvar241=0;intvar242=0;intvar243=0;intvar244=0;intvar245=0;intvar246=0;intvar247=0;intvar248=0;intvar249=0;intvar250=0;intvar251=0;intvar252=0;intvar253=0;intvar254=0;intvar255=0;intvar256=0;intvar257=0;intvar258=0;intvar259=0;intvar260=0;intvar261=0;intvar262=0;intvar263=0;intvar264
```

### AutoDecompiler Final Turn (2 turns, comp_ok=True, crash_absence=False)
```c
void func0(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
} void __attribute__((noinline)) __cpm__exit(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
}
```

## Case 3: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `1`

### Obfuscated IDA Pseudocode (Input)
```c
/* ANGR_DECOMPILE_FAILED */
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
voidfunc1(intarg1){intvar183=0;intvar184=0;intvar185=0;intvar186=0;intvar187=0;intvar188=0;intvar189=0;intvar190=0;intvar191=0;intvar192=0;intvar193=0;intvar194=0;intvar195=0;intvar196=0;intvar197=0;intvar198=0;intvar199=0;intvar200=0;intvar201=0;intvar202=0;intvar203=0;intvar204=0;intvar205=0;intvar206=0;intvar207=0;intvar208=0;intvar209=0;intvar210=0;intvar211=0;intvar212=0;intvar213=0;intvar214=0;intvar215=0;intvar216=0;intvar217=0;intvar218=0;intvar219=0;intvar220=0;intvar221=0;intvar222=0;intvar223=0;intvar224=0;intvar225=0;intvar226=0;intvar227=0;intvar228=0;intvar229=0;intvar230=0;intvar231=0;intvar232=0;intvar233=0;intvar234=0;intvar235=0;intvar236=0;intvar237=0;intvar238=0;intvar239=0;intvar240=0;intvar241=0;intvar242=0;intvar243=0;intvar244=0;intvar245=0;intvar246=0;intvar247=0;intvar248=0;intvar249=0;intvar250=0;intvar251=0;intvar252=0;intvar253=0;intvar254=0;intvar255=0;intvar256=0;intvar257=0;intvar258=0;intvar259=0;intvar260=0;intvar261=0;intvar262=0;intvar263=0;intvar264
```

### AutoDecompiler Final Turn (2 turns, comp_ok=True, crash_absence=False)
```c
void func0(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
} void __attribute__((noinline)) __cpm__exit(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
}
```

## Case 4: `func0` (MultiLevel / FLA_MBA_Opaque / O0)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `1`

### Obfuscated IDA Pseudocode (Input)
```c
/* ANGR_DECOMPILE_FAILED */
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
voidfunc1(intarg1){intvar183=0;intvar184=0;intvar185=0;intvar186=0;intvar187=0;intvar188=0;intvar189=0;intvar190=0;intvar191=0;intvar192=0;intvar193=0;intvar194=0;intvar195=0;intvar196=0;intvar197=0;intvar198=0;intvar199=0;intvar200=0;intvar201=0;intvar202=0;intvar203=0;intvar204=0;intvar205=0;intvar206=0;intvar207=0;intvar208=0;intvar209=0;intvar210=0;intvar211=0;intvar212=0;intvar213=0;intvar214=0;intvar215=0;intvar216=0;intvar217=0;intvar218=0;intvar219=0;intvar220=0;intvar221=0;intvar222=0;intvar223=0;intvar224=0;intvar225=0;intvar226=0;intvar227=0;intvar228=0;intvar229=0;intvar230=0;intvar231=0;intvar232=0;intvar233=0;intvar234=0;intvar235=0;intvar236=0;intvar237=0;intvar238=0;intvar239=0;intvar240=0;intvar241=0;intvar242=0;intvar243=0;intvar244=0;intvar245=0;intvar246=0;intvar247=0;intvar248=0;intvar249=0;intvar250=0;intvar251=0;intvar252=0;intvar253=0;intvar254=0;intvar255=0;intvar256=0;intvar257=0;intvar258=0;intvar259=0;intvar260=0;intvar261=0;intvar262=0;intvar263=0;intvar264
```

## Case 5: `func0` (MultiLevel / FLA_MBA_Opaque / O1)
- **Broken Decompiler Artifact Flag:** `True` | Obf LOC: `1`

### Obfuscated IDA Pseudocode (Input)
```c
/* ANGR_DECOMPILE_FAILED */
```

### SK2Decompile Phase 1 IR vs Phase 2
```c
voidfunc1(intarg1){intvar183=0;intvar184=0;intvar185=0;intvar186=0;intvar187=0;intvar188=0;intvar189=0;intvar190=0;intvar191=0;intvar192=0;intvar193=0;intvar194=0;intvar195=0;intvar196=0;intvar197=0;intvar198=0;intvar199=0;intvar200=0;intvar201=0;intvar202=0;intvar203=0;intvar204=0;intvar205=0;intvar206=0;intvar207=0;intvar208=0;intvar209=0;intvar210=0;intvar211=0;intvar212=0;intvar213=0;intvar214=0;intvar215=0;intvar216=0;intvar217=0;intvar218=0;intvar219=0;intvar220=0;intvar221=0;intvar222=0;intvar223=0;intvar224=0;intvar225=0;intvar226=0;intvar227=0;intvar228=0;intvar229=0;intvar230=0;intvar231=0;intvar232=0;intvar233=0;intvar234=0;intvar235=0;intvar236=0;intvar237=0;intvar238=0;intvar239=0;intvar240=0;intvar241=0;intvar242=0;intvar243=0;intvar244=0;intvar245=0;intvar246=0;intvar247=0;intvar248=0;intvar249=0;intvar250=0;intvar251=0;intvar252=0;intvar253=0;intvar254=0;intvar255=0;intvar256=0;intvar257=0;intvar258=0;intvar259=0;intvar260=0;intvar261=0;intvar262=0;intvar263=0;intvar264
```

### AutoDecompiler Final Turn (2 turns, comp_ok=True, crash_absence=False)
```c
void func0(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
} void __attribute__((noinline)) __cpm__exit(int status) {
    if (status == 0) {
        __cpm__exit_success();
    } else {
        __cpm__exit_fail(status);
    }
}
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
intfunc1(char*a,char*b){intc;{_string_t_c_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_t_
```

### AutoDecompiler Final Turn (3 turns, comp_ok=False, crash_absence=False)
```c
int sub_4011C0(char *s1, char *s2)
{
 signed int v3;
 unsigned int v4;
 int v5;
 signed int v6;

 v6 = dword_404078;
 if (dword_404078 >= 0xa && (((signed char) *((char *) (&dword_40405C)) - 1) * (signed char) *((char *)(&dword_40405C))) & 1)
  goto LABEL_20;
 while (1) {
  v3 = strcmp(*((char **)s1), *(s2));
  v6 = dword_404078;
  if (!(dword_404078 >= 0xa && (((signed char) *((char *) (&dword_40405C)) - 1) * (signed char) *((char *)(&dword_40405C))) & 1))
   return v3;
LABEL_20:
  v4 = strcmp(*(s2), *(s1));
 }
}
```
