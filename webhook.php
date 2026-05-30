<?php
// webhook.php - Auto payment verification for escrow bot

$db = new SQLite3('escrow_deals.db');
$BOT_TOKEN = "8944443894:AAGqNCKNnauNVXGimdavhHb-0N9jmgx620c";
$OWNER_ID = 8586849798;

$input = file_get_contents('php://input');
$data = json_decode($input, true);

if (!$data && isset($_POST['text'])) {
    $data = $_POST;
}

$sms_text = $data['text'] ?? '';
$sms_from = $data['from'] ?? '';

if (empty($sms_text)) {
    http_response_code(400);
    exit('No SMS data');
}

// Extract UTR and Amount
$utr = '';
$amount = 0;

// UTR pattern
preg_match('/(?:UTR|Transaction ID|Ref No)[:\s]*([A-Z0-9]{10,18})/i', $sms_text, $utr_match);
if ($utr_match) $utr = $utr_match[1];

// Amount pattern
preg_match('/(?:Rs\.?|INR)\s?(\d+(?:\.\d{2})?)/i', $sms_text, $amount_match);
if ($amount_match) $amount = floatval($amount_match[1]);

if ($amount == 0) {
    preg_match('/credited with INR (\d+(?:\.\d{2})?)/i', $sms_text, $amount_match);
    if ($amount_match) $amount = floatval($amount_match[1]);
}

if ($utr && $amount > 0) {
    // Check if this payment matches any pending deal
    $deal = $db->querySingle("SELECT * FROM deals WHERE amount = $amount AND status = 'awaiting_payment' ORDER BY id DESC LIMIT 1", true);
    
    if ($deal) {
        // Update deal status
        $db->exec("UPDATE deals SET payment_confirmed = 1, utr = '$utr', status = 'payment_received' WHERE deal_id = '{$deal['deal_id']}'");
        
        // Stylish message
        $message = "✅ 𝑷𝑨𝒀𝑴𝑬𝑵𝑻 𝑹𝑬𝑪𝑬𝑰𝑽𝑬𝑫\n\n"
                 . "➤ 𝑫𝑬𝑨𝑳 𝑰𝑫: #{$deal['deal_id']}\n"
                 . "➤ 𝑨𝑴𝑶𝑼𝑵𝑻: ₹$amount\n"
                 . "➤ 𝑼𝑻𝑹: $utr\n\n"
                 . "━━━━━━━━━━━━━━━━━━\n"
                 . "➤ 𝑪𝑶𝑵𝑻𝑰𝑵𝑼𝑬 𝒀𝑶𝑼𝑹 𝑫𝑬𝑨𝑳\n"
                 . "➤ 𝑰𝑵 𝑷𝑹𝑰𝑽𝑨𝑻𝑬\n"
                 . "━━━━━━━━━━━━━━━━━━";
        
        // Send to owner
        file_get_contents("https://api.telegram.org/bot{$BOT_TOKEN}/sendMessage?chat_id={$OWNER_ID}&text=" . urlencode($message));
        
        // Send to buyer and seller
        if ($deal['buyer_chat_id']) {
            file_get_contents("https://api.telegram.org/bot{$BOT_TOKEN}/sendMessage?chat_id={$deal['buyer_chat_id']}&text=" . urlencode($message));
        }
        if ($deal['seller_chat_id']) {
            file_get_contents("https://api.telegram.org/bot{$BOT_TOKEN}/sendMessage?chat_id={$deal['seller_chat_id']}&text=" . urlencode($message));
        }
        
        echo "Payment verified for deal #{$deal['deal_id']}";
    } else {
        echo "No matching deal found for amount ₹$amount";
    }
} else {
    echo "Could not extract UTR or amount from SMS";
}

http_response_code(200);
?>