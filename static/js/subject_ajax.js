$(function () {
    const form = $("#subjectForm");
    if (!form.length) return;

    const submit = $("#subject_register_btn");
    let saving = false;

    function feedback(message, ok) {
        $("#acknowledge").stop(true, true).text(message).css("color", ok ? "green" : "red")
            .show().delay(3000).fadeOut();
    }

    form.on("submit", function (event) {
        event.preventDefault();
        if (saving) return;
        saving = true;
        submit.prop("disabled", true);

        $.ajax({
            url: "/subject/add_subject/",
            method: "POST",
            data: {
                stream_id: form.find("#stream_id").val(),
                subject_name: form.find("#subject_name").val(),
                csrfmiddlewaretoken: form.find("input[name=csrfmiddlewaretoken]").val()
            }
        }).done(function (response) {
            form.find("#subject_name").val("");
            $("#subjectList").html(response.subjects);
            feedback(response.message, true);
        }).fail(function (error) {
            feedback(error.responseJSON?.message || "An error occurred", false);
        }).always(function () {
            saving = false;
            submit.prop("disabled", false);
        });
    });
});
