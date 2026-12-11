//! Fast independent simulator for Crown of Cinders.
//!
//! This mirrors the rules implemented in the Stake Engine math SDK game (gamestate.py and friends)
//! but runs millions of rounds per second. It is used for two things only:
//!   1. tuning reel strips and the paytable before the (slow) SDK book generation, and
//!   2. cross-checking the SDK implementation statistically.
//! It never produces shipped files. The SDK books and lookup tables are the real math.
//!
//! Usage: fastsim <game_dir> <mode> <rounds> [seed]
//!   modes: base | ember | bonus | inferno | phoenix | feat:<spins>:<prelit>:<guar>
use std::collections::HashMap;
use std::{env, fs, thread};

const R: usize = 6;
const ROWS: usize = 5;
const NPAY: usize = 9;
const W: u8 = 9;
const S: u8 = 10;
const P: u8 = 11;
const NAMES: [&str; 12] = ["H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4", "L5", "W", "S", "P"];
const WINCAP: u64 = 500_000; // tenths of a bet
const CAP_BASE: u32 = 20;
const CAP_FREE: u32 = 256;

struct Rng {
    s: [u64; 4],
}
impl Rng {
    fn new(seed: u64) -> Self {
        let mut z = seed.wrapping_add(0x9E3779B97F4A7C15);
        let mut s = [0u64; 4];
        for v in s.iter_mut() {
            z = z.wrapping_add(0x9E3779B97F4A7C15);
            let mut x = z;
            x = (x ^ (x >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
            x = (x ^ (x >> 27)).wrapping_mul(0x94D049BB133111EB);
            *v = x ^ (x >> 31);
        }
        Rng { s }
    }
    #[inline]
    fn next(&mut self) -> u64 {
        let r = (self.s[0].wrapping_add(self.s[3])).rotate_left(23).wrapping_add(self.s[0]);
        let t = self.s[1] << 17;
        self.s[2] ^= self.s[0];
        self.s[3] ^= self.s[1];
        self.s[1] ^= self.s[2];
        self.s[0] ^= self.s[3];
        self.s[2] ^= t;
        self.s[3] = self.s[3].rotate_left(45);
        r
    }
    #[inline]
    fn below(&mut self, n: usize) -> usize {
        (((self.next() >> 32) * n as u64) >> 32) as usize
    }
}

#[derive(Clone)]
struct Game {
    pay: [[u64; 7]; NPAY],
    br: Vec<Vec<u8>>,
    fr: Vec<Vec<u8>>,
    sets: HashMap<String, Vec<Vec<u8>>>,
    feats: HashMap<String, (u32, usize, u8, String)>,
    fs_spins: [u32; 7],
    prelit_vals: Vec<u32>,
    ember_fs_boost: f64,
}

fn load_reels(path: &str) -> Vec<Vec<u8>> {
    let txt = fs::read_to_string(path).expect(path);
    let mut reels = vec![Vec::new(); R];
    for line in txt.lines() {
        if line.trim().is_empty() {
            continue;
        }
        for (i, tok) in line.trim().split(',').enumerate() {
            let id = NAMES.iter().position(|n| *n == tok.trim()).expect("bad symbol") as u8;
            reels[i].push(id);
        }
    }
    reels
}

struct St {
    board: [[u8; ROWS]; R],
    emb: [[u32; ROWS]; R],
    pos: [usize; R],
}

#[derive(Default, Clone)]
struct Extra {
    phoenix: u64,
    tumbles: u64,
}

fn phoenix_double(st: &mut St, cap: u32) {
    for r in 0..R {
        for row in 0..ROWS {
            let e = st.emb[r][row];
            st.emb[r][row] = if e == 0 { 2 } else { (e * 2).min(cap) };
        }
    }
}

/// One reveal plus its whole tumble chain. Returns (win in tenths, crowns on the final board).
fn chain(
    g: &Game,
    strip: &[Vec<u8>],
    st: &mut St,
    rng: &mut Rng,
    cap: u32,
    force_p: bool,
    room: u64,
    ex: &mut Extra,
) -> (u64, usize) {
    for r in 0..R {
        let len = strip[r].len();
        st.pos[r] = rng.below(len);
        for row in 0..ROWS {
            st.board[r][row] = strip[r][(st.pos[r] + row) % len];
        }
    }
    let mut new_p = 0;
    for r in 0..R {
        for row in 0..ROWS {
            if st.board[r][row] == P {
                new_p += 1;
            }
        }
    }
    if force_p && new_p == 0 {
        loop {
            let r = 1 + rng.below(4);
            let row = rng.below(ROWS);
            if st.board[r][row] != S {
                st.board[r][row] = P;
                break;
            }
        }
        new_p = 1;
    }
    let mut total = 0u64;
    loop {
        for _ in 0..new_p {
            phoenix_double(st, cap);
            ex.phoenix += 1;
        }
        let mut explode = [[false; ROWS]; R];
        let mut win = 0u64;
        for s in 0..NPAY as u8 {
            let mut n = [0u64; R];
            let mut e = [0u64; R];
            let mut z = [0u64; R];
            let mut kind = 0;
            for r in 0..R {
                for row in 0..ROWS {
                    let c = st.board[r][row];
                    if c == s || (r > 0 && (c == W || c == P)) {
                        n[r] += 1;
                        e[r] += st.emb[r][row] as u64;
                        if st.emb[r][row] == 0 {
                            z[r] += 1;
                        }
                    }
                }
                if n[r] == 0 {
                    break;
                }
                kind += 1;
            }
            if kind >= 3 {
                let ways: u64 = n[..kind].iter().product();
                let mut mw: u64 = z[..kind].iter().product();
                for r in 0..kind {
                    mw += e[r] * (ways / n[r]);
                }
                win += g.pay[s as usize][kind] * mw;
                for r in 0..kind {
                    for row in 0..ROWS {
                        let c = st.board[r][row];
                        if c == s || (r > 0 && (c == W || c == P)) {
                            explode[r][row] = true;
                        }
                    }
                }
            }
        }
        if win == 0 {
            break;
        }
        total += win;
        if total >= room {
            break;
        }
        ex.tumbles += 1;
        new_p = 0;
        for r in 0..R {
            let len = strip[r].len();
            let mut kept = [0u8; ROWS];
            let mut k = 0;
            for row in 0..ROWS {
                if explode[r][row] {
                    let e = st.emb[r][row];
                    st.emb[r][row] = if e == 0 { 2 } else { (e + 1).min(cap) };
                } else {
                    kept[k] = st.board[r][row];
                    k += 1;
                }
            }
            let gone = ROWS - k;
            for i in 0..k {
                st.board[r][gone + i] = kept[i];
            }
            for i in 0..gone {
                st.pos[r] = (st.pos[r] + len - 1) % len;
                let sym = strip[r][st.pos[r]];
                if sym == P {
                    new_p += 1;
                }
                st.board[r][gone - 1 - i] = sym;
            }
        }
    }
    let mut sc = 0;
    for r in 0..R {
        for row in 0..ROWS {
            if st.board[r][row] == S {
                sc += 1;
            }
        }
    }
    (total, sc)
}

fn prelight(st: &mut St, rng: &mut Rng, count: usize, vals: &[u32]) {
    let mut done = 0;
    while done < count {
        let r = rng.below(R);
        let row = rng.below(ROWS);
        if st.emb[r][row] == 0 {
            st.emb[r][row] = vals[rng.below(vals.len())];
            done += 1;
        }
    }
}

/// guar: 0 none, 1 Inferno (one forced Phoenix on a random spin 1..=4), 2 Phoenix Rising (every 3rd spin)
fn feature(g: &Game, strip: &[Vec<u8>], rng: &mut Rng, spins: u32, prelit: usize, guar: u8, already: u64, ex: &mut Extra) -> u64 {
    let mut st = St { board: [[0; ROWS]; R], emb: [[0; ROWS]; R], pos: [0; R] };
    prelight(&mut st, rng, prelit, &g.prelit_vals);
    let mut tot = spins;
    let mut fs = 0;
    let k = 1 + rng.below(4) as u32;
    let mut total = 0u64;
    let ph_start = ex.phoenix;
    while fs < tot {
        fs += 1;
        let force = match guar {
            1 => fs == k,
            2 => fs % 3 == 0,
            3 => fs == 4 && ex.phoenix == ph_start,
            4 => fs % 4 == 0,
            _ => false,
        };
        let room = WINCAP - already - total;
        let (w, sc) = chain(g, strip, &mut st, rng, CAP_FREE, force, room, ex);
        total += w;
        if already + total >= WINCAP {
            return WINCAP - already;
        }
        if sc >= 3 {
            tot += 5;
        } else if sc == 2 {
            tot += 3;
        }
    }
    total
}

#[derive(Default, Clone)]
struct Stats {
    hist: HashMap<u64, u64>,
    n: u64,
    base_sum: u64,
    fs_sum: u64,
    fs_count: [u64; 7],
    fs_sum_by: [u64; 7],
    ex: Extra,
}

fn run(g: &Game, mode: &str, n: u64, seed: u64) -> Stats {
    let mut rng = Rng::new(seed);
    let mut s = Stats::default();
    let parts: Vec<&str> = mode.split(':').collect();
    for _ in 0..n {
        let win;
        match parts[0] {
            "base" | "ember" => {
                let mut st = St { board: [[0; ROWS]; R], emb: [[0; ROWS]; R], pos: [0; R] };
                if parts[0] == "ember" {
                    prelight(&mut st, &mut rng, 3, &[2]);
                }
                let mut dummy = Extra::default();
                let (b, mut sc) = chain(g, &g.br, &mut st, &mut rng, CAP_BASE, false, WINCAP, &mut dummy);
                let b = b.min(WINCAP);
                let mut f = 0;
                // ember mode: extra free-spin triggers are modelled as a plain probability boost
                if parts[0] == "ember" && sc < 3 && g.ember_fs_boost > 0.0 {
                    if (rng.next() >> 11) as f64 / (1u64 << 53) as f64 <= g.ember_fs_boost {
                        sc = 3;
                    }
                }
                if sc >= 3 && b < WINCAP {
                    let sc = sc.min(6);
                    let ft = &g.feats[if sc >= 5 { "inferno" } else { "bonus" }];
                    f = feature(g, &g.sets[&ft.3], &mut rng, g.fs_spins[sc], ft.1, ft.2, b, &mut s.ex);
                    s.fs_count[sc] += 1;
                    s.fs_sum_by[sc] += f;
                }
                s.base_sum += b;
                s.fs_sum += f;
                win = b + f;
            }
            "bonus" | "inferno" | "phoenix" => {
                let ft = &g.feats[parts[0]];
                win = feature(g, &g.sets[&ft.3], &mut rng, ft.0, ft.1, ft.2, 0, &mut s.ex)
            }
            "feat" => {
                win = feature(
                    g,
                    &g.sets[parts[4]],
                    &mut rng,
                    parts[1].parse().unwrap(),
                    parts[2].parse().unwrap(),
                    parts[3].parse().unwrap(),
                    0,
                    &mut s.ex,
                )
            }
            _ => panic!("unknown mode"),
        }
        *s.hist.entry(win).or_insert(0) += 1;
        s.n += 1;
    }
    s
}

fn main() {
    let a: Vec<String> = env::args().collect();
    let dir = &a[1];
    let mode = a[2].clone();
    let n: u64 = a[3].parse::<f64>().unwrap() as u64;
    let seed: u64 = a.get(4).map(|x| x.parse().unwrap()).unwrap_or(1);
    let mut g = Game {
        pay: [[0; 7]; NPAY],
        br: load_reels(&format!("{dir}/reels/BR0.csv")),
        fr: load_reels(&format!("{dir}/reels/FR0.csv")),
        fs_spins: [0, 0, 0, 8, 10, 12, 15],
        prelit_vals: vec![2, 3, 4, 5],
        ember_fs_boost: 0.0,
        sets: HashMap::new(),
        feats: HashMap::new(),
    };
    for e in fs::read_dir(format!("{dir}/reels")).unwrap() {
        let pth = e.unwrap().path();
        let name = pth.file_stem().unwrap().to_str().unwrap().to_string();
        g.sets.insert(name, load_reels(pth.to_str().unwrap()));
    }
    for line in fs::read_to_string(format!("{dir}/tools/pay.txt")).unwrap().lines() {
        let t: Vec<&str> = line.split_whitespace().collect();
        if t.is_empty() || t[0].starts_with('#') {
            continue;
        }
        if t[0] == "ember_fs_boost" {
            g.ember_fs_boost = t[1].parse().unwrap();
            continue;
        }
        if t[0] == "feature" {
            g.feats.insert(t[1].to_string(), (t[2].parse().unwrap(), t[3].parse().unwrap(), t[4].parse().unwrap(), t[5].to_string()));
            continue;
        }
        if t[0] == "feature" {
            g.feats.insert(t[1].to_string(), (t[2].parse().unwrap(), t[3].parse().unwrap(), t[4].parse().unwrap(), t[5].to_string()));
            continue;
        }
        let id = NAMES.iter().position(|x| *x == t[0]).unwrap();
        for k in 0..4 {
            g.pay[id][3 + k] = t[1 + k].parse().unwrap();
        }
    }
    let threads = 4u64;
    let mut hs = Vec::new();
    for t in 0..threads {
        let g2 = g.clone();
        let m = mode.clone();
        hs.push(thread::spawn(move || run(&g2, &m, n / threads, seed * 1000 + t)));
    }
    let mut s = Stats::default();
    for h in hs {
        let p = h.join().unwrap();
        for (k, v) in p.hist {
            *s.hist.entry(k).or_insert(0) += v;
        }
        s.n += p.n;
        s.base_sum += p.base_sum;
        s.fs_sum += p.fs_sum;
        for i in 0..7 {
            s.fs_count[i] += p.fs_count[i];
            s.fs_sum_by[i] += p.fs_sum_by[i];
        }
        s.ex.phoenix += p.ex.phoenix;
    }
    let cost: f64 = match mode.as_str() {
        "ember" => 3.0,
        "bonus" => 100.0,
        "inferno" => 300.0,
        "phoenix" => 1000.0,
        _ => 1.0,
    };
    let nf = s.n as f64;
    let mut wins: Vec<(u64, u64)> = s.hist.iter().map(|(k, v)| (*k, *v)).collect();
    wins.sort();
    let mean = wins.iter().map(|(k, v)| *k as f64 * *v as f64).sum::<f64>() / nf / 10.0;
    let var = wins.iter().map(|(k, v)| (*k as f64 / 10.0 - mean).powi(2) * *v as f64).sum::<f64>() / nf;
    let p0 = *s.hist.get(&0).unwrap_or(&0) as f64 / nf;
    let pcap = *s.hist.get(&WINCAP).unwrap_or(&0) as f64 / nf;
    let pge = wins.iter().filter(|(k, _)| *k as f64 / 10.0 >= cost).map(|(_, v)| *v).sum::<u64>() as f64 / nf;
    println!("mode {mode}  rounds {}  cost {cost}", s.n);
    println!("mean win {:.4}x  RTP {:.4}  std(in cost units) {:.2}", mean, mean / cost, var.sqrt() / cost);
    println!("hit rate 1 in {:.3}  P(win>=cost) {:.4}  P(max) 1 in {:.0}", 1.0 / (1.0 - p0), pge, 1.0 / pcap);
    let edges = [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, 5000.0, 49999.9, 1e9];
    println!("win range (x cost)   prob        rtp share");
    for i in 0..edges.len() - 1 {
        let (lo, hi) = (edges[i] * cost, edges[i + 1] * cost);
        let mut pr = 0.0;
        let mut rt = 0.0;
        for (k, v) in &wins {
            let x = *k as f64 / 10.0;
            let inb = if cost > 1.0 && i == edges.len() - 2 { x >= 49999.9 } else if cost > 1.0 { x >= lo && x < hi && x < 49999.9 } else { x >= lo && x < hi };
            if inb && x > 0.0 {
                pr += *v as f64 / nf;
                rt += x * *v as f64 / nf / cost;
            }
        }
        if pr > 0.0 {
            println!("  [{:>7}, {:>9})  {:.6}   {:.4}", edges[i], if i == edges.len() - 2 { "max".to_string() } else { format!("{}", edges[i + 1]) }, pr, rt);
        }
    }
    let q = |p: f64| {
        let mut acc = 0.0;
        for (k, v) in &wins {
            acc += *v as f64 / nf;
            if acc >= p {
                return *k as f64 / 10.0;
            }
        }
        0.0
    };
    println!("quantiles p10 {} p25 {} p50 {} p75 {} p90 {} p99 {} p99.9 {}", q(0.1), q(0.25), q(0.5), q(0.75), q(0.9), q(0.99), q(0.999));
    let feats: u64 = s.fs_count.iter().sum();
    if mode == "base" || mode == "ember" {
        println!("base-game RTP {:.4}  free-spins RTP {:.4}", s.base_sum as f64 / nf / 10.0 / cost, s.fs_sum as f64 / nf / 10.0 / cost);
        println!("free spins 1 in {:.1}  avg feature win {:.2}x", nf / feats as f64, s.fs_sum as f64 / feats.max(1) as f64 / 10.0);
        for i in 3..7 {
            println!("  {} crowns: 1 in {:.0}, avg {:.1}x", i, nf / s.fs_count[i] as f64, s.fs_sum_by[i] as f64 / s.fs_count[i].max(1) as f64 / 10.0);
        }
        println!("avg phoenix per feature {:.3}", s.ex.phoenix as f64 / feats.max(1) as f64);
    } else {
        println!("avg phoenix per feature {:.3}", s.ex.phoenix as f64 / nf);
    }
}
