document.addEventListener("DOMContentLoaded", function () {

    function attachHandler() {
        const btn = document.getElementById("pay-btn");

        if (btn) {
            console.log("Button found ✅");

            if (btn.dataset.bound === "true") return;
            btn.dataset.bound = "true";

            btn.onclick = async function () {
                try {
                    console.log("Pay button clicked 🚀");

                    const res = await fetch("/create-order", {
                        method: "POST"
                    });

                    const order = await res.json();
                    console.log("Order:", order);

                    if (!order || !order.id) {
                        alert("Order creation failed ❌");
                        return;
                    }

                    const options = {
                        key: "rzp_test_SScqDRWAH5614T",
                        amount: order.amount,
                        currency: "INR",
                        name: "Weather Dashboard",
                        description: "Access Payment",
                        order_id: order.id,

                        // ✅ ONLY ADDITION (FOR UPI)
                        config: {
                            display: {
                                blocks: {
                                    upi: {
                                        name: "Pay using UPI",
                                        instruments: [
                                            { method: "upi" }
                                        ]
                                    }
                                },
                                sequence: ["block.upi"],
                                preferences: {
                                    show_default_blocks: true
                                }
                            }
                        },

                        handler: async function (response) {
                            try {
                                console.log("Payment success:", response);

                                const verify = await fetch("/verify-payment", {
                                    method: "POST",
                                    headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify({
                                        ...response,
                                        email: localStorage.getItem("email")
                                    })
                                });

                                const result = await verify.json();
                                console.log("Verify result:", result);

                                if (result.status === "success") {
                                    alert("Payment Successful ✅");
                                    window.location.reload();
                                } else {
                                    alert("Verification failed ❌");
                                }

                            } catch (err) {
                                console.error("Verify error:", err);
                                alert("Verification error ❌");
                            }
                        },

                        prefill: {
                            name: "Test User",
                            email: localStorage.getItem("email"),
                            contact: "9641505396"
                        },

                        theme: {
                            color: "#3399cc"
                        }
                    };

                    const rzp = new Razorpay(options);
                    rzp.open();

                } catch (err) {
                    console.error("Payment error:", err);
                    alert("Something went wrong ❌");
                }
            };

        } else {
            console.log("Button not found yet...");
            setTimeout(attachHandler, 1000);
        }
    }

    attachHandler();
});