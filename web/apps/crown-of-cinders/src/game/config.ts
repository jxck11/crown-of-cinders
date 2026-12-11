// Generated from the math SDK front-end config (library/configs/config_fe_crown_of_cinders.json).
export default {
	"providerName": "1000x_games",
	"gameName": "crown_of_cinders",
	"gameID": "crown_of_cinders",
	"rtp": 0.967,
	"numReels": 6,
	"numRows": [
		5,
		5,
		5,
		5,
		5,
		5
	],
	"betModes": {
		"base": {
			"cost": 1.0,
			"feature": true,
			"buyBonus": false,
			"rtp": 0.967,
			"max_win": 50000.0
		},
		"ember": {
			"cost": 3.0,
			"feature": true,
			"buyBonus": false,
			"rtp": 0.967,
			"max_win": 50000.0
		},
		"bonus": {
			"cost": 100.0,
			"feature": false,
			"buyBonus": true,
			"rtp": 0.967,
			"max_win": 50000.0
		},
		"inferno": {
			"cost": 300.0,
			"feature": false,
			"buyBonus": true,
			"rtp": 0.967,
			"max_win": 50000.0
		},
		"phoenix": {
			"cost": 1000.0,
			"feature": false,
			"buyBonus": true,
			"rtp": 0.967,
			"max_win": 50000.0
		}
	},
	"symbols": {
		"H1": {
			"paytable": [
				{
					"3": 0.2
				},
				{
					"4": 0.5
				},
				{
					"5": 1.5
				},
				{
					"6": 5.0
				}
			]
		},
		"H2": {
			"paytable": [
				{
					"3": 0.2
				},
				{
					"4": 0.4
				},
				{
					"5": 1.0
				},
				{
					"6": 3.0
				}
			]
		},
		"H3": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.3
				},
				{
					"5": 0.8
				},
				{
					"6": 2.0
				}
			]
		},
		"H4": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.2
				},
				{
					"5": 0.5
				},
				{
					"6": 1.5
				}
			]
		},
		"L1": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.2
				},
				{
					"5": 0.3
				},
				{
					"6": 0.8
				}
			]
		},
		"L2": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.1
				},
				{
					"5": 0.3
				},
				{
					"6": 0.6
				}
			]
		},
		"L3": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.1
				},
				{
					"5": 0.2
				},
				{
					"6": 0.5
				}
			]
		},
		"L4": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.1
				},
				{
					"5": 0.2
				},
				{
					"6": 0.4
				}
			]
		},
		"L5": {
			"paytable": [
				{
					"3": 0.1
				},
				{
					"4": 0.1
				},
				{
					"5": 0.2
				},
				{
					"6": 0.3
				}
			]
		},
		"W": {
			"paytable": null,
			"special_properties": [
				"wild"
			]
		},
		"P": {
			"paytable": null,
			"special_properties": [
				"wild",
				"phoenix"
			]
		},
		"S": {
			"paytable": null,
			"special_properties": [
				"scatter"
			]
		}
	},
	"paddingReels": {
		"basegame": [],
		"freegame": []
	}
} as const;
