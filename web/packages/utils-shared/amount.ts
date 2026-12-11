import { BOOK_AMOUNT_MULTIPLIER } from 'constants-shared/bet';
import { stateBet } from 'state-shared';

// How each currency is shown: its sign, whether the sign goes after the number, and its decimals.
// Codes that are not listed are shown as "10.00 CODE".
type CurrencyDisplay = { symbol: string; decimals?: number; after?: boolean };

const CURRENCY_DISPLAY: Record<string, CurrencyDisplay> = {
	USD: { symbol: '$' },
	CAD: { symbol: 'CA$' },
	JPY: { symbol: '¥', decimals: 0 },
	EUR: { symbol: '€' },
	RUB: { symbol: '₽' },
	CNY: { symbol: 'CN¥' },
	PHP: { symbol: '₱' },
	INR: { symbol: '₹' },
	IDR: { symbol: 'Rp', decimals: 0 },
	KRW: { symbol: '₩', decimals: 0 },
	BRL: { symbol: 'R$' },
	MXN: { symbol: 'MX$' },
	DKK: { symbol: 'KR', after: true },
	PLN: { symbol: 'zł', after: true },
	VND: { symbol: '₫', decimals: 0, after: true },
	TRY: { symbol: '₺' },
	CLP: { symbol: 'CLP', decimals: 0, after: true },
	ARS: { symbol: 'ARS', after: true },
	PEN: { symbol: 'S/', after: true },
	NGN: { symbol: '₦' },
	SAR: { symbol: 'SAR', after: true },
	ILS: { symbol: 'ILS', after: true },
	AED: { symbol: 'AED', after: true },
	TWD: { symbol: 'NT$' },
	NOK: { symbol: 'kr' },
	KWD: { symbol: 'KD' },
	JOD: { symbol: 'JD' },
	CRC: { symbol: '₡' },
	TND: { symbol: 'TND', after: true },
	SGD: { symbol: 'SG$' },
	MYR: { symbol: 'RM' },
	OMR: { symbol: 'OMR', after: true },
	QAR: { symbol: 'QAR', after: true },
	BHD: { symbol: 'BD' },
	// social casino coins
	XGC: { symbol: 'GC', after: true },
	XSC: { symbol: 'SC', after: true },
	XEC: { symbol: 'SC', after: true },
	// crypto
	USDT: { symbol: 'USDT', after: true },
	USDC: { symbol: 'USDC', after: true },
	BTC: { symbol: 'BTC', decimals: 6, after: true },
	ETH: { symbol: 'ETH', decimals: 6, after: true },
	LTC: { symbol: 'LTC', decimals: 6, after: true },
};

const MAX_EXTRA_DECIMALS = 4;

// bookEventAmount: is the amount or win numbers in the events of books, e.g. the amount in setTotalWin bookEvent
// if betting on $1,   100 bookEventAmount equals to $1.    betAmountMultiplier is (100 / BOOK_AMOUNT_MULTIPLIER =) 1
// if betting on $0.5,  50 bookEventAmount equals to $0.25. betAmountMultiplier is ( 50 / BOOK_AMOUNT_MULTIPLIER =) 0.5

export const bookEventAmountToBetAmountMultiplier = (bookEventAmount: number) =>
	bookEventAmount / BOOK_AMOUNT_MULTIPLIER;

export const bookEventAmountToNormalisedAmount = (bookEventAmount: number) => {
	const betAmountMultiplier = bookEventAmountToBetAmountMultiplier(bookEventAmount);
	return stateBet.wageredBetAmount * betAmountMultiplier;
};

export const numberToFloat = (value: number) => Number.parseFloat(`${value}`);

// The usual decimals for the currency, and more when the amount is finer than that
// (a win of 0.004 on a 0.01 bet must not read as 0.00).
const decimalsFor = (value: number, decimals: number) => {
	for (let extra = 0; extra < MAX_EXTRA_DECIMALS; extra += 1) {
		const factor = 10 ** (decimals + extra);
		if (Math.abs(Math.round(value * factor) / factor - value) < 1e-9) return decimals + extra;
	}
	return decimals + MAX_EXTRA_DECIMALS;
};

export const numberToCurrencyString = (value: number, currency: string = stateBet.currency) => {
	const code = `${currency || ''}`.toUpperCase();
	const display = CURRENCY_DISPLAY[code] ?? { symbol: code, after: true };
	const amount = Number.isFinite(numberToFloat(value)) ? numberToFloat(value) : 0;
	// Extra decimals are only allowed as far as the current bet can produce them (a tenth of the bet),
	// so a count-up passing through 4.544 still reads 4.54 while a 0.004 win on a 0.01 bet is shown in full.
	const usual = display.decimals ?? 2;
	const finest = decimalsFor(Math.abs(stateBet.wageredBetAmount || stateBet.betAmount || 1) / 10, usual);
	const rounded = Math.round(Math.abs(amount) * 10 ** finest) / 10 ** finest;
	const decimals = decimalsFor(rounded, usual);
	const digits = rounded.toLocaleString('en-US', {
		minimumFractionDigits: decimals,
		maximumFractionDigits: decimals,
	});
	const sign = amount < 0 && rounded > 0 ? '-' : '';

	if (!display.symbol) return `${sign}${digits}`;
	return display.after ? `${sign}${digits} ${display.symbol}` : `${sign}${display.symbol}${digits}`;
};

export const bookEventAmountToCurrencyString = (bookEventAmount: number) => {
	const normalisedAmount = bookEventAmountToNormalisedAmount(bookEventAmount);
	return numberToCurrencyString(normalisedAmount);
};
